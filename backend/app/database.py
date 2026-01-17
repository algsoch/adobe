import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

class ComplianceDatabase:
    """SQLite database for storing compliance checks and analytics"""
    
    def __init__(self, db_path: str = "data/compliance.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Compliance checks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compliance_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                design_id TEXT NOT NULL,
                brand_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                compliance_score INTEGER NOT NULL,
                status TEXT NOT NULL,
                violations_count INTEGER NOT NULL,
                processing_time_ms REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                elements_json TEXT,
                violations_json TEXT,
                ai_insights_json TEXT
            )
        """)
        
        # Brand rules table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS brand_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand_id TEXT NOT NULL,
                rule_category TEXT NOT NULL,
                rule_name TEXT NOT NULL,
                rule_config TEXT NOT NULL,
                severity TEXT NOT NULL,
                enabled BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                name TEXT,
                email TEXT,
                total_checks INTEGER DEFAULT 0,
                last_check DATETIME
            )
        """)
        
        # Templates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id TEXT UNIQUE NOT NULL,
                brand_id TEXT NOT NULL,
                template_type TEXT NOT NULL,
                industry TEXT NOT NULL,
                elements_json TEXT NOT NULL,
                compliance_score INTEGER NOT NULL,
                created_by TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def log_compliance_check(self, check_data: Dict) -> int:
        """Log a compliance check"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO compliance_checks 
            (design_id, brand_id, user_id, compliance_score, status, 
             violations_count, processing_time_ms, elements_json, 
             violations_json, ai_insights_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            check_data['design_id'],
            check_data['brand_id'],
            check_data['user_id'],
            check_data['compliance_score'],
            check_data['status'],
            len(check_data.get('violations', [])),
            check_data['processing_time_ms'],
            json.dumps(check_data.get('elements', [])),
            json.dumps(check_data.get('violations', [])),
            json.dumps(check_data.get('ai_insights', {}))
        ))
        
        check_id = cursor.lastrowid
        
        # Update user stats
        cursor.execute("""
            INSERT INTO users (user_id, total_checks, last_check)
            VALUES (?, 1, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                total_checks = total_checks + 1,
                last_check = CURRENT_TIMESTAMP
        """, (check_data['user_id'],))
        
        conn.commit()
        conn.close()
        return check_id
    
    def get_analytics(self, brand_id: Optional[str] = None, days: int = 7) -> Dict:
        """Get analytics data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        where_clause = "WHERE timestamp >= datetime('now', '-' || ? || ' days')"
        params = [days]
        
        if brand_id:
            where_clause += " AND brand_id = ?"
            params.append(brand_id)
        
        # Summary stats
        cursor.execute(f"""
            SELECT 
                COUNT(*) as total_checks,
                AVG(compliance_score) as avg_score,
                SUM(violations_count) as total_violations,
                AVG(violations_count) as avg_violations
            FROM compliance_checks
            {where_clause}
        """, params)
        
        summary = cursor.fetchone()
        
        # Status distribution
        cursor.execute(f"""
            SELECT status, COUNT(*) as count
            FROM compliance_checks
            {where_clause}
            GROUP BY status
        """, params)
        
        status_distribution = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Top users
        cursor.execute(f"""
            SELECT user_id, COUNT(*) as checks
            FROM compliance_checks
            {where_clause}
            GROUP BY user_id
            ORDER BY checks DESC
            LIMIT 10
        """, params)
        
        top_users = [{'user_id': row[0], 'checks': row[1]} for row in cursor.fetchall()]
        
        # Trend data (last 7 days)
        cursor.execute(f"""
            SELECT 
                DATE(timestamp) as date,
                AVG(compliance_score) as avg_score,
                COUNT(*) as count
            FROM compliance_checks
            {where_clause}
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
            LIMIT 7
        """, params)
        
        trend_data = [
            {'date': row[0], 'avg_score': round(row[1], 2), 'count': row[2]}
            for row in cursor.fetchall()
        ]
        
        conn.close()
        
        return {
            'summary': {
                'total_checks': summary[0] or 0,
                'average_compliance_score': round(summary[1] or 0, 2),
                'total_violations': summary[2] or 0,
                'average_violations_per_check': round(summary[3] or 0, 2)
            },
            'status_distribution': status_distribution,
            'top_users': top_users,
            'trend_data': trend_data
        }
    
    def add_brand_rule(self, rule_data: Dict) -> int:
        """Add a new brand rule"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO brand_rules 
            (brand_id, rule_category, rule_name, rule_config, severity)
            VALUES (?, ?, ?, ?, ?)
        """, (
            rule_data['brand_id'],
            rule_data['rule_category'],
            rule_data['rule_name'],
            json.dumps(rule_data['rule_config']),
            rule_data['severity']
        ))
        
        rule_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return rule_id
    
    def get_brand_rules(self, brand_id: str) -> List[Dict]:
        """Get all rules for a brand"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, rule_category, rule_name, rule_config, 
                   severity, enabled, created_at
            FROM brand_rules
            WHERE brand_id = ?
            ORDER BY created_at DESC
        """, (brand_id,))
        
        rules = []
        for row in cursor.fetchall():
            rules.append({
                'id': row[0],
                'rule_category': row[1],
                'rule_name': row[2],
                'rule_config': json.loads(row[3]),
                'severity': row[4],
                'enabled': bool(row[5]),
                'created_at': row[6]
            })
        
        conn.close()
        return rules
    
    def update_brand_rule(self, rule_id: int, rule_data: Dict):
        """Update a brand rule"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE brand_rules
            SET rule_config = ?, severity = ?, 
                enabled = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            json.dumps(rule_data['rule_config']),
            rule_data.get('severity'),
            rule_data.get('enabled', True),
            rule_id
        ))
        
        conn.commit()
        conn.close()
    
    def delete_brand_rule(self, rule_id: int):
        """Delete a brand rule"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM brand_rules WHERE id = ?", (rule_id,))
        conn.commit()
        conn.close()
    
    def save_template(self, template_data: Dict) -> int:
        """Save a generated template"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO templates 
            (template_id, brand_id, template_type, industry, 
             elements_json, compliance_score, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            template_data['template_id'],
            template_data['brand_id'],
            template_data['template_type'],
            template_data['industry'],
            json.dumps(template_data['elements']),
            template_data['compliance_score'],
            template_data.get('created_by', 'system')
        ))
        
        template_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return template_id
    
    def get_templates(self, brand_id: Optional[str] = None, 
                     template_type: Optional[str] = None) -> List[Dict]:
        """Get saved templates"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM templates WHERE 1=1"
        params = []
        
        if brand_id:
            query += " AND brand_id = ?"
            params.append(brand_id)
        
        if template_type:
            query += " AND template_type = ?"
            params.append(template_type)
        
        query += " ORDER BY created_at DESC LIMIT 50"
        
        cursor.execute(query, params)
        
        templates = []
        for row in cursor.fetchall():
            templates.append({
                'id': row[0],
                'template_id': row[1],
                'brand_id': row[2],
                'template_type': row[3],
                'industry': row[4],
                'elements': json.loads(row[5]),
                'compliance_score': row[6],
                'created_by': row[7],
                'created_at': row[8]
            })
        
        conn.close()
        return templates
