"""
Database module for INTELLICT AI
Handles PostgreSQL database connections and operations for persistent storage.
"""

import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager


DATABASE_URL = os.getenv("DATABASE_URL")


@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = None
    try:
        conn = psycopg2.connect(DATABASE_URL)
        yield conn
    finally:
        if conn:
            conn.close()


def init_database():
    """Initialize database tables."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    title VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    conversation_id INTEGER REFERENCES conversations(id) ON DELETE CASCADE,
                    role VARCHAR(20) NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS schematics (
                    id SERIAL PRIMARY KEY,
                    conversation_id INTEGER REFERENCES conversations(id) ON DELETE CASCADE,
                    message_id INTEGER REFERENCES messages(id) ON DELETE CASCADE,
                    schemdraw_code TEXT,
                    image_data BYTEA,
                    image_format VARCHAR(10) DEFAULT 'png',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS project_templates (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    category VARCHAR(100) NOT NULL,
                    description TEXT,
                    prompt_template TEXT NOT NULL,
                    icon VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()


def create_project(name: str, description: str = "") -> int:
    """Create a new project and return its ID."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO projects (name, description) VALUES (%s, %s) RETURNING id",
                (name, description)
            )
            project_id = cur.fetchone()[0]
            conn.commit()
            return project_id


def get_projects() -> List[Dict[str, Any]]:
    """Get all projects."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM projects ORDER BY updated_at DESC"
            )
            return [dict(row) for row in cur.fetchall()]


def get_project(project_id: int) -> Optional[Dict[str, Any]]:
    """Get a specific project by ID."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM projects WHERE id = %s",
                (project_id,)
            )
            row = cur.fetchone()
            return dict(row) if row else None


def update_project(project_id: int, name: str = None, description: str = None):
    """Update a project."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            updates = []
            values = []
            if name:
                updates.append("name = %s")
                values.append(name)
            if description is not None:
                updates.append("description = %s")
                values.append(description)
            updates.append("updated_at = CURRENT_TIMESTAMP")
            values.append(project_id)
            
            if updates:
                query = f"UPDATE projects SET {', '.join(updates)} WHERE id = %s"
                cur.execute(query, values)
                conn.commit()


def delete_project(project_id: int):
    """Delete a project and all associated data."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM projects WHERE id = %s", (project_id,))
            conn.commit()


def create_conversation(project_id: int, title: str = "New Conversation") -> int:
    """Create a new conversation in a project."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO conversations (project_id, title) VALUES (%s, %s) RETURNING id",
                (project_id, title)
            )
            conversation_id = cur.fetchone()[0]
            conn.commit()
            return conversation_id


def get_conversations(project_id: int) -> List[Dict[str, Any]]:
    """Get all conversations for a project."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM conversations WHERE project_id = %s ORDER BY updated_at DESC",
                (project_id,)
            )
            return [dict(row) for row in cur.fetchall()]


def get_conversation(conversation_id: int) -> Optional[Dict[str, Any]]:
    """Get a specific conversation."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM conversations WHERE id = %s",
                (conversation_id,)
            )
            row = cur.fetchone()
            return dict(row) if row else None


def update_conversation_title(conversation_id: int, title: str):
    """Update conversation title."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE conversations SET title = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (title, conversation_id)
            )
            conn.commit()


def add_message(conversation_id: int, role: str, content: str) -> int:
    """Add a message to a conversation."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s) RETURNING id",
                (conversation_id, role, content)
            )
            message_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (conversation_id,)
            )
            conn.commit()
            return message_id


def get_messages(conversation_id: int) -> List[Dict[str, Any]]:
    """Get all messages for a conversation."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM messages WHERE conversation_id = %s ORDER BY created_at ASC",
                (conversation_id,)
            )
            return [dict(row) for row in cur.fetchall()]


def save_schematic(conversation_id: int, message_id: int, schemdraw_code: str, 
                   image_data: bytes, image_format: str = 'png') -> int:
    """Save a generated schematic."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO schematics 
                   (conversation_id, message_id, schemdraw_code, image_data, image_format) 
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (conversation_id, message_id, schemdraw_code, 
                 psycopg2.Binary(image_data), image_format)
            )
            schematic_id = cur.fetchone()[0]
            conn.commit()
            return schematic_id


def get_schematics(conversation_id: int) -> List[Dict[str, Any]]:
    """Get all schematics for a conversation."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT id, conversation_id, message_id, schemdraw_code, image_format, created_at FROM schematics WHERE conversation_id = %s ORDER BY created_at DESC",
                (conversation_id,)
            )
            return [dict(row) for row in cur.fetchall()]


def get_schematic_image(schematic_id: int) -> Optional[bytes]:
    """Get schematic image data."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT image_data FROM schematics WHERE id = %s",
                (schematic_id,)
            )
            row = cur.fetchone()
            return bytes(row[0]) if row else None


def create_template(name: str, category: str, description: str, 
                   prompt_template: str, icon: str = "🔧") -> int:
    """Create a project template."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO project_templates 
                   (name, category, description, prompt_template, icon) 
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (name, category, description, prompt_template, icon)
            )
            template_id = cur.fetchone()[0]
            conn.commit()
            return template_id


def get_templates(category: str = None) -> List[Dict[str, Any]]:
    """Get project templates, optionally filtered by category."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if category:
                cur.execute(
                    "SELECT * FROM project_templates WHERE category = %s ORDER BY name",
                    (category,)
                )
            else:
                cur.execute("SELECT * FROM project_templates ORDER BY category, name")
            return [dict(row) for row in cur.fetchall()]


def get_template(template_id: int) -> Optional[Dict[str, Any]]:
    """Get a specific template."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM project_templates WHERE id = %s",
                (template_id,)
            )
            row = cur.fetchone()
            return dict(row) if row else None


def seed_default_templates():
    """Seed the database with default project templates."""
    templates = [
        {
            "name": "LED Blinker",
            "category": "Basic Electronics",
            "description": "Simple LED blinking circuit with microcontroller",
            "prompt_template": "Design a complete LED blinker circuit using {microcontroller}. Include: schematic, code, and component list. The LED should blink at {frequency}Hz.",
            "icon": "💡"
        },
        {
            "name": "Motor Control (DC)",
            "category": "Motor Control",
            "description": "DC motor speed and direction control",
            "prompt_template": "Design a DC motor control circuit with speed and direction control using {microcontroller} and {driver}. Motor specifications: {voltage}V, {current}A. Include PWM control and safety features.",
            "icon": "⚙️"
        },
        {
            "name": "Motor Control (Stepper)",
            "category": "Motor Control",
            "description": "Stepper motor position control",
            "prompt_template": "Design a stepper motor control circuit using {microcontroller} and {driver} driver. Stepper: {type} type, {steps} steps/rev. Include position control and homing capability.",
            "icon": "🔄"
        },
        {
            "name": "Temperature Sensor",
            "category": "IoT Sensors",
            "description": "Temperature monitoring with data logging",
            "prompt_template": "Design a temperature monitoring system using {microcontroller} and {sensor} sensor. Include: temperature display, data logging to {storage}, and alarm when temperature exceeds {threshold}°C.",
            "icon": "🌡️"
        },
        {
            "name": "Humidity & Temperature",
            "category": "IoT Sensors",
            "description": "Environmental monitoring station",
            "prompt_template": "Design an environmental monitoring station using {microcontroller} with {sensor} sensor. Display readings on {display} and send data via {communication} every {interval} minutes.",
            "icon": "💧"
        },
        {
            "name": "Soil Moisture Sensor",
            "category": "IoT Sensors",
            "description": "Plant watering automation",
            "prompt_template": "Design an automatic plant watering system using {microcontroller}. Include soil moisture sensor, water pump control, and notification when water level is low. Threshold: {threshold}%.",
            "icon": "🌱"
        },
        {
            "name": "Linear Voltage Regulator",
            "category": "Power Supplies",
            "description": "Fixed or adjustable voltage regulator",
            "prompt_template": "Design a {type} voltage regulator circuit. Input: {input_voltage}V, Output: {output_voltage}V at {current}A. Include thermal protection and input/output capacitors.",
            "icon": "🔋"
        },
        {
            "name": "Buck Converter",
            "category": "Power Supplies",
            "description": "Step-down switching regulator",
            "prompt_template": "Design a buck converter circuit. Input: {input_voltage}V, Output: {output_voltage}V at {current}A. Switching frequency: {frequency}kHz. Include inductor and capacitor calculations.",
            "icon": "⚡"
        },
        {
            "name": "Boost Converter",
            "category": "Power Supplies",
            "description": "Step-up switching regulator",
            "prompt_template": "Design a boost converter circuit. Input: {input_voltage}V, Output: {output_voltage}V at {current}A. Include all calculations for inductor, capacitor, and duty cycle.",
            "icon": "📈"
        },
        {
            "name": "WiFi Weather Station",
            "category": "IoT Projects",
            "description": "Internet-connected weather monitoring",
            "prompt_template": "Design a WiFi weather station using {microcontroller}. Sensors: temperature, humidity, barometric pressure. Upload data to {platform} every {interval} minutes.",
            "icon": "🌤️"
        },
        {
            "name": "MQTT IoT Node",
            "category": "IoT Projects",
            "description": "Generic MQTT-enabled sensor node",
            "prompt_template": "Design an MQTT IoT node using {microcontroller} with {sensor}. Connect to broker at {broker_address}, publish to topic {topic}. Include reconnection handling.",
            "icon": "📡"
        },
        {
            "name": "Ultrasonic Distance Meter",
            "category": "Measurement",
            "description": "Distance measurement with display",
            "prompt_template": "Design an ultrasonic distance meter using {microcontroller} and HC-SR04 sensor. Display distance on {display}. Range: {min_distance}cm to {max_distance}cm.",
            "icon": "📏"
        },
    ]
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM project_templates")
            count = cur.fetchone()[0]
            
            if count == 0:
                for template in templates:
                    cur.execute(
                        """INSERT INTO project_templates 
                           (name, category, description, prompt_template, icon) 
                           VALUES (%s, %s, %s, %s, %s)""",
                        (template["name"], template["category"], 
                         template["description"], template["prompt_template"], 
                         template["icon"])
                    )
                conn.commit()
