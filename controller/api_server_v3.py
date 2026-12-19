#!/usr/bin/env python3
"""
Enhanced API Server with:
- Persistent chat history (survives refresh)
- Persistent intent history
- End-to-end verification of applied intents
- Database storage (SQLite)
"""
import eventlet
eventlet.monkey_patch()

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import logging
import json
import time
import os
import sqlite3
from datetime import datetime
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Get the web directory path
web_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web')
data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
os.makedirs(data_dir, exist_ok=True)

# Database path
DB_PATH = os.path.join(data_dir, 'sdn_history.db')

app = Flask(__name__, static_folder=web_dir, static_url_path='')
CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global references
controller = None
conversation_mgr = None
next_intent_id = 1


# ============================================================================
# DATABASE MANAGEMENT
# ============================================================================

def init_database():
    """Initialize SQLite database with tables for persistent storage"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Chat history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            intent_data TEXT,
            action TEXT
        )
    ''')
    
    # Intent history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS intent_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            intent_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            policy TEXT,
            priority INTEGER,
            action TEXT,
            protocol TEXT,
            bandwidth TEXT,
            status TEXT DEFAULT 'proposed',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            applied_at DATETIME,
            verified_at DATETIME,
            verification_status TEXT,
            intent_json TEXT,
            flows_installed INTEGER DEFAULT 0,
            user_id TEXT
        )
    ''')
    
    # Flow verification table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flow_verification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            intent_id TEXT NOT NULL,
            dpid TEXT NOT NULL,
            flow_match TEXT,
            expected_action TEXT,
            actual_action TEXT,
            verification_status TEXT,
            verified_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            packet_count INTEGER DEFAULT 0,
            byte_count INTEGER DEFAULT 0,
            FOREIGN KEY (intent_id) REFERENCES intent_history(intent_id)
        )
    ''')
    
    # Network statistics table (for graphs that persist)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS network_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            throughput REAL,
            latency REAL,
            packet_loss REAL,
            active_flows INTEGER
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("✅ Database initialized at: " + DB_PATH)


@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# ============================================================================
# CHAT HISTORY PERSISTENCE
# ============================================================================

def save_chat_message(user_id, role, content, intent_data=None, action=None):
    """Save chat message to database"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO chat_history (user_id, role, content, intent_data, action)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, role, content, json.dumps(intent_data) if intent_data else None, action))
            conn.commit()
            logger.info(f"💾 Saved chat message for user {user_id}")
    except Exception as e:
        logger.error(f"❌ Error saving chat message: {e}")


def get_chat_history(user_id, limit=50):
    """Retrieve chat history for a user"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT role, content, timestamp, intent_data, action
                FROM chat_history
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (user_id, limit))
            
            messages = []
            for row in cursor.fetchall():
                msg = {
                    'role': row['role'],
                    'content': row['content'],
                    'timestamp': row['timestamp']
                }
                if row['intent_data']:
                    msg['intent'] = json.loads(row['intent_data'])
                if row['action']:
                    msg['action'] = row['action']
                messages.append(msg)
            
            # Reverse to get chronological order
            messages.reverse()
            logger.info(f"📜 Retrieved {len(messages)} messages for user {user_id}")
            return messages
    except Exception as e:
        logger.error(f"❌ Error retrieving chat history: {e}")
        return []


def clear_chat_history(user_id):
    """Clear chat history for a user"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM chat_history WHERE user_id = ?', (user_id,))
            conn.commit()
            logger.info(f"🗑️ Cleared chat history for user {user_id}")
            return True
    except Exception as e:
        logger.error(f"❌ Error clearing chat history: {e}")
        return False


# ============================================================================
# INTENT HISTORY PERSISTENCE
# ============================================================================

def save_intent_to_history(intent_id, intent_data, user_id, status='proposed'):
    """Save intent to history database"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO intent_history 
                (intent_id, name, policy, priority, action, protocol, bandwidth, 
                 status, intent_json, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                intent_id,
                intent_data.get('name', 'Unknown Intent'),
                intent_data.get('policy', 'custom'),
                intent_data.get('priority', 50),
                intent_data.get('action', 'allow'),
                intent_data.get('protocol', 'tcp'),
                intent_data.get('bandwidth', 'unlimited'),
                status,
                json.dumps(intent_data),
                user_id
            ))
            conn.commit()
            logger.info(f"💾 Saved intent {intent_id} to history")
    except Exception as e:
        logger.error(f"❌ Error saving intent to history: {e}")


def update_intent_status(intent_id, status, flows_installed=None):
    """Update intent status in database"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            if status == 'applied':
                cursor.execute('''
                    UPDATE intent_history 
                    SET status = ?, applied_at = CURRENT_TIMESTAMP, flows_installed = ?
                    WHERE intent_id = ?
                ''', (status, flows_installed, intent_id))
            else:
                cursor.execute('''
                    UPDATE intent_history 
                    SET status = ?
                    WHERE intent_id = ?
                ''', (status, intent_id))
            conn.commit()
            logger.info(f"✅ Updated intent {intent_id} status to {status}")
    except Exception as e:
        logger.error(f"❌ Error updating intent status: {e}")


def get_intent_history(limit=100):
    """Retrieve all intent history"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT intent_id, name, policy, priority, action, protocol, 
                       bandwidth, status, created_at, applied_at, verified_at,
                       verification_status, flows_installed
                FROM intent_history
                ORDER BY created_at DESC
                LIMIT ?
            ''', (limit,))
            
            intents = []
            for row in cursor.fetchall():
                intents.append({
                    'id': row['intent_id'],
                    'name': row['name'],
                    'policy': row['policy'],
                    'priority': row['priority'],
                    'action': row['action'],
                    'protocol': row['protocol'],
                    'bandwidth': row['bandwidth'],
                    'status': row['status'],
                    'created_at': row['created_at'],
                    'applied_at': row['applied_at'],
                    'verified_at': row['verified_at'],
                    'verification_status': row['verification_status'],
                    'flows_installed': row['flows_installed']
                })
            
            logger.info(f"📜 Retrieved {len(intents)} intents from history")
            return intents
    except Exception as e:
        logger.error(f"❌ Error retrieving intent history: {e}")
        return []


# ============================================================================
# INTENT VERIFICATION
# ============================================================================

def verify_intent_applied(intent_id):
    """
    Verify that an intent was actually applied to the network
    by checking flow tables in the controller
    """
    try:
        if not controller:
            logger.warning("⚠️ Controller not available for verification")
            return {'verified': False, 'reason': 'controller_unavailable'}
        
        # Get the intent from active_intents
        intent = None
        for active_intent in controller.active_intents:
            if active_intent.get('id') == intent_id:
                intent = active_intent
                break
        
        if not intent:
            logger.warning(f"⚠️ Intent {intent_id} not found in active intents")
            return {'verified': False, 'reason': 'intent_not_found'}
        
        # Check flow statistics to see if flows are actually installed
        verification_results = []
        total_flows_found = 0
        
        for dpid, dpid_flows in controller.flow_stats.items():
            for flow_id, flow in dpid_flows.items():
                # Check if this flow matches our intent priority
                if flow.get('priority') == intent.get('priority'):
                    total_flows_found += 1
                    verification_results.append({
                        'dpid': f"{dpid:016x}",
                        'flow_id': flow_id,
                        'match': str(flow.get('match', {})),
                        'priority': flow.get('priority'),
                        'packet_count': flow.get('packet_count', 0),
                        'byte_count': flow.get('byte_count', 0)
                    })
                    
                    # Save to flow verification table
                    with get_db() as conn:
                        cursor = conn.cursor()
                        cursor.execute('''
                            INSERT INTO flow_verification 
                            (intent_id, dpid, flow_match, expected_action, 
                             actual_action, verification_status, packet_count, byte_count)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            intent_id,
                            f"{dpid:016x}",
                            str(flow.get('match', {})),
                            intent.get('action', 'unknown'),
                            'applied',
                            'verified',
                            flow.get('packet_count', 0),
                            flow.get('byte_count', 0)
                        ))
                        conn.commit()
        
        # Determine verification status
        flows_expected = intent.get('flows_installed', 0)
        
        if total_flows_found >= flows_expected:
            verification_status = 'verified'
            logger.info(f"✅ Intent {intent_id} VERIFIED: {total_flows_found} flows found")
        elif total_flows_found > 0:
            verification_status = 'partially_verified'
            logger.warning(f"⚠️ Intent {intent_id} PARTIALLY VERIFIED: {total_flows_found}/{flows_expected} flows")
        else:
            verification_status = 'not_verified'
            logger.error(f"❌ Intent {intent_id} NOT VERIFIED: No flows found")
        
        # Update database
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE intent_history 
                SET verified_at = CURRENT_TIMESTAMP, verification_status = ?
                WHERE intent_id = ?
            ''', (verification_status, intent_id))
            conn.commit()
        
        return {
            'verified': verification_status in ['verified', 'partially_verified'],
            'status': verification_status,
            'flows_found': total_flows_found,
            'flows_expected': flows_expected,
            'details': verification_results
        }
        
    except Exception as e:
        logger.error(f"❌ Error verifying intent: {e}", exc_info=True)
        return {'verified': False, 'reason': str(e)}


# ============================================================================
# NETWORK STATISTICS PERSISTENCE
# ============================================================================

def save_network_stats(stats):
    """Save network statistics to database"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO network_stats (throughput, latency, packet_loss, active_flows)
                VALUES (?, ?, ?, ?)
            ''', (
                stats.get('throughput', 0),
                stats.get('latency', 0),
                stats.get('packetLoss', 0),
                stats.get('activeFlows', 0)
            ))
            conn.commit()
            
            # Keep only last 1000 records (about 50 minutes at 3s intervals)
            cursor.execute('''
                DELETE FROM network_stats 
                WHERE id NOT IN (
                    SELECT id FROM network_stats 
                    ORDER BY timestamp DESC LIMIT 1000
                )
            ''')
            conn.commit()
    except Exception as e:
        logger.error(f"❌ Error saving network stats: {e}")


def get_network_stats_history(limit=100):
    """Retrieve historical network statistics"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT timestamp, throughput, latency, packet_loss, active_flows
                FROM network_stats
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            stats = []
            for row in cursor.fetchall():
                stats.append({
                    'timestamp': row['timestamp'],
                    'throughput': row['throughput'],
                    'latency': row['latency'],
                    'packetLoss': row['packet_loss'],
                    'activeFlows': row['active_flows']
                })
            
            stats.reverse()  # Chronological order
            return stats
    except Exception as e:
        logger.error(f"❌ Error retrieving network stats: {e}")
        return []


# ============================================================================
# FLASK ROUTES
# ============================================================================

def set_controller(ctrl):
    """Set the SDN controller instance"""
    global controller
    controller = ctrl
    logger.info("✅ SDN Controller registered with API server")


def set_conversation_manager(conv_mgr):
    """Set the conversation manager instance"""
    global conversation_mgr
    conversation_mgr = conv_mgr
    logger.info("✅ Conversation Manager registered with API server")


@app.route('/', methods=['GET'])
def serve_index():
    """Serve the main index.html"""
    return send_from_directory(web_dir, 'index.html')


@app.route('/topology', methods=['GET'])
def serve_topology():
    """Serve the topology.html"""
    return send_from_directory(web_dir, 'topology.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'controller_connected': controller is not None,
        'llm_enabled': conversation_mgr.use_llm if conversation_mgr else False,
        'database': 'connected'
    })


@app.route('/api/chat/history/<user_id>', methods=['GET'])
def get_user_chat_history(user_id):
    """Get chat history for a user (survives refresh)"""
    try:
        limit = request.args.get('limit', 50, type=int)
        history = get_chat_history(user_id, limit)
        return jsonify({'history': history}), 200
    except Exception as e:
        logger.error(f"❌ Error getting chat history: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/intents', methods=['GET'])
def get_intents():
    """Get all active intents (from controller and history)"""
    try:
        # Get from controller
        controller_intents = controller.get_intents() if controller else []
        
        # Get from database history
        history_intents = get_intent_history()
        
        # Merge and deduplicate
        intent_map = {}
        
        # Add controller intents (current state)
        for intent in controller_intents:
            intent_map[intent['id']] = intent
        
        # Add historical intents that aren't in controller
        for intent in history_intents:
            if intent['id'] not in intent_map:
                intent_map[intent['id']] = intent
        
        all_intents = list(intent_map.values())
        
        logger.info(f"📋 Returning {len(all_intents)} intents (controller + history)")
        return jsonify(all_intents), 200
    except Exception as e:
        logger.error(f"❌ Error getting intents: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/intents/history', methods=['GET'])
def get_intents_history():
    """Get intent history"""
    try:
        limit = request.args.get('limit', 100, type=int)
        history = get_intent_history(limit)
        return jsonify(history), 200
    except Exception as e:
        logger.error(f"❌ Error getting intent history: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/intents/<intent_id>/verify', methods=['POST'])
def verify_intent_endpoint(intent_id):
    """Verify that an intent was applied correctly"""
    try:
        verification_result = verify_intent_applied(intent_id)
        return jsonify(verification_result), 200
    except Exception as e:
        logger.error(f"❌ Error verifying intent: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/intents/<int:intent_id>', methods=['DELETE'])
def delete_intent(intent_id):
    """Delete an intent"""
    try:
        if controller:
            success = controller.delete_intent(intent_id)
            if success:
                # Update database
                update_intent_status(str(intent_id), 'deleted')
                socketio.emit('intent_deleted', {'id': intent_id})
                logger.info(f"🗑️ Intent {intent_id} deleted")
                return jsonify({'success': True})
            else:
                return jsonify({'error': 'Intent not found'}), 404
        else:
            return jsonify({'error': 'Controller not available'}), 503
    except Exception as e:
        logger.error(f"❌ Error deleting intent: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/flows', methods=['GET'])
def get_flows():
    """Get all active flows"""
    try:
        if controller:
            flows = controller.get_flow_stats()
            logger.info(f"🌊 Returning flows data")
            return jsonify(flows)
        else:
            return jsonify({}), 200
    except Exception as e:
        logger.error(f"❌ Error getting flows: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get network statistics"""
    try:
        if controller:
            stats = controller.get_network_load()
            
            # Save to database for history
            save_network_stats(stats)
            
            logger.debug(f"📊 Stats: {stats}")
            return jsonify(stats)
        else:
            # Return simulated data when controller not available
            import random
            stats = {
                'throughput': round(random.uniform(50, 150), 2),
                'latency': round(random.uniform(3, 15), 2),
                'activeFlows': random.randint(5, 20),
                'packetLoss': round(random.uniform(0, 0.05), 4)
            }
            save_network_stats(stats)
            return jsonify(stats)
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return jsonify({
            'throughput': 0,
            'latency': 0,
            'activeFlows': 0,
            'packetLoss': 0
        }), 200


@app.route('/api/stats/history', methods=['GET'])
def get_stats_history():
    """Get historical network statistics"""
    try:
        limit = request.args.get('limit', 100, type=int)
        history = get_network_stats_history(limit)
        return jsonify(history), 200
    except Exception as e:
        logger.error(f"❌ Error getting stats history: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/topology', methods=['GET'])
def get_topology():
    """Get network topology"""
    try:
        if controller:
            switches = list(controller.datapaths.keys())
            
            hosts = []
            for dpid, mac_table in controller.mac_to_port.items():
                for mac in mac_table.keys():
                    hosts.append({
                        'mac': mac,
                        'port': mac_table[mac],
                        'switch': dpid
                    })
            
            topology = {
                'switches': switches,
                'hosts': hosts,
                'controller': {
                    'id': 'main_controller',
                    'address': '127.0.0.1:6655'
                }
            }
            
            logger.info(f"📡 Topology: {len(switches)} switches, {len(hosts)} hosts")
            return jsonify(topology)
        else:
            return jsonify({
                'switches': ['br0'],
                'hosts': [],
                'controller': {
                    'id': 'main_controller',
                    'address': '127.0.0.1:6655'
                }
            })
    except Exception as e:
        logger.error(f"❌ Error getting topology: {e}")
        return jsonify({
            'switches': ['br0'],
            'hosts': [],
            'controller': {'id': 'main_controller', 'address': '127.0.0.1:6655'}
        }), 200


@app.route('/api/chat', methods=['POST'])
def chat():
    """Process chat message with persistent history"""
    global next_intent_id
    
    try:
        data = request.get_json()
        if not data:
            logger.error("❌ No JSON data received")
            return jsonify({
                'response': 'No data received',
                'action': 'error'
            }), 400
        
        user_id = data.get('user_id', 'anonymous')
        message = data.get('message', '').strip()
        
        if not message:
            logger.error("❌ Empty message received")
            return jsonify({
                'response': 'Please provide a message',
                'action': 'error'
            }), 400
        
        logger.info(f"💬 Chat from {user_id}: {message}")
        
        # Save user message to database
        save_chat_message(user_id, 'user', message)
        
        if not conversation_mgr:
            logger.error("❌ Conversation manager not available")
            return jsonify({
                'response': 'Conversation manager not initialized. Please check server logs.',
                'action': 'error'
            }), 503
        
        # Process with conversation manager
        response = conversation_mgr.process_message(user_id, message)
        logger.info(f"🤖 Raw response from LLM: {response}")
        
        # Parse response
        parsed_response = None
        if isinstance(response, str):
            try:
                parsed_response = json.loads(response)
                logger.info(f"✅ Parsed JSON response: {parsed_response}")
            except json.JSONDecodeError as e:
                logger.error(f"❌ Failed to parse JSON response: {e}")
                parsed_response = {
                    'response': response,
                    'action': 'error'
                }
        else:
            parsed_response = response
        
        # Validate response structure
        if not isinstance(parsed_response, dict):
            logger.error(f"❌ Response is not a dict: {type(parsed_response)}")
            parsed_response = {
                'response': str(parsed_response),
                'action': 'error'
            }
        
        if 'response' not in parsed_response:
            logger.warning("⚠️ Response missing 'response' field, adding default")
            parsed_response['response'] = 'I processed your request but couldn\'t generate a proper response.'
        
        # Save assistant message to database
        save_chat_message(
            user_id, 
            'assistant', 
            parsed_response['response'],
            intent_data=parsed_response.get('intent'),
            action=parsed_response.get('action')
        )
        
        # Check if intent should be applied
        if parsed_response.get('action') == 'apply' and parsed_response.get('intent'):
            intent_data = parsed_response['intent']
            intent_id = next_intent_id
            next_intent_id += 1
            
            # Save to history as proposed
            save_intent_to_history(str(intent_id), intent_data, user_id, status='proposed')
            
            # Apply intent to controller
            if controller:
                result = controller.apply_intent(intent_data)

                if result:
                    actual_intent_id = result
                    parsed_response['action'] = 'applied'
                    parsed_response['intent_id'] = actual_intent_id
                    logger.info(f"✅ Intent {actual_intent_id} applied successfully")

                    # Update status to applied
                    intent_details = None
                    for intent in controller.active_intents:
                        if intent.get('id') == actual_intent_id:
                            intent_details = intent
                            break
                    
                    flows_installed = intent_details.get('flows_installed', 0) if intent_details else 0
                    update_intent_status(actual_intent_id, 'applied', flows_installed)
                    
                    # Emit update to all connected clients
                    socketio.emit('intent_updated', {
                        'id': actual_intent_id,
                        'intent': intent_details
                    })
                    
                    # VERIFY INTENT AFTER 2 SECONDS
                    def verify_later():
                        time.sleep(2)
                        verification = verify_intent_applied(actual_intent_id)
                        socketio.emit('intent_verified', {
                            'id': actual_intent_id,
                            'verification': verification
                        })
                        logger.info(f"🔍 Intent {actual_intent_id} verification: {verification}")
                    
                    # Run verification in background
                    import threading
                    verify_thread = threading.Thread(target=verify_later, daemon=True)
                    verify_thread.start()
                    
                else:
                    parsed_response['action'] = 'failed'
                    parsed_response['response'] += '\n\nFailed to apply the configuration to the network.'
                    logger.error(f"❌ Failed to apply intent {intent_id}")
                    update_intent_status(str(intent_id), 'failed')
            else:
                parsed_response['action'] = 'no_controller'
                parsed_response['response'] += '\n\nController not available.'
                logger.warning("⚠️ Controller not available for intent application")
        
        logger.info(f"📤 Final response: {parsed_response}")
        return jsonify(parsed_response), 200
        
    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {e}", exc_info=True)
        return jsonify({
            'response': f'An error occurred: {str(e)}',
            'action': 'error'
        }), 500


@app.route('/api/chat/clear/<user_id>', methods=['DELETE'])
def clear_chat(user_id):
    """Clear chat history for a user"""
    try:
        success = clear_chat_history(user_id)
        if success:
            # Also clear from conversation manager
            if conversation_mgr and user_id in conversation_mgr.conversations:
                del conversation_mgr.conversations[user_id]
            logger.info(f"🗑️ Cleared all chat data for user {user_id}")
        return jsonify({'success': success})
    except Exception as e:
        logger.error(f"❌ Error clearing chat: {e}")
        return jsonify({'error': str(e)}), 500


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"🔌 Client connected: {request.sid}")
    emit('connection_response', {'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"🔌 Client disconnected: {request.sid}")


@socketio.on('chat_message')
def handle_chat_message(data):
    """Handle chat message via WebSocket"""
    logger.info(f"💬 WebSocket chat message: {data}")
    emit('chat_message', data, broadcast=True)


def run_api_server(port=8080, host='0.0.0.0'):
    """Run the API server"""
    logger.info(f"🚀 Starting Enhanced API server on {host}:{port}")
    
    # Initialize database
    init_database()
    
    try:
        socketio.run(app, host=host, port=port, debug=False, use_reloader=False)
    except Exception as e:
        logger.error(f"❌ API server failed: {e}")
        raise


if __name__ == '__main__':
    run_api_server()
