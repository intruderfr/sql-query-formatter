#!/usr/bin/env python3
"""
SQL Query Formatter & Optimizer

A powerful CLI tool for formatting, validating, and optimizing SQL queries.
Supports multiple SQL dialects and provides performance suggestions.
"""

import argparse
import re
import sys
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class SQLDialect(Enum):
    """Supported SQL dialects"""
    MYSQL = "mysql"
    POSTGRESQL = "postgresql" 
    SQLITE = "sqlite"
    MSSQL = "mssql"
    ORACLE = "oracle"
    GENERIC = "generic"


@dataclass
class OptimizationSuggestion:
    """Represents an optimization suggestion"""
    type: str
    severity: str  # 'low', 'medium', 'high'
    message: str
    suggestion: str
    line_number: Optional[int] = None


class SQLFormatter:
    """Main SQL formatting and optimization class"""
    
    def __init__(self, dialect: SQLDialect = SQLDialect.GENERIC):
        self.dialect = dialect
        self.keywords = self._load_keywords()
        self.functions = self._load_functions()
        
    def _load_keywords(self) -> List[str]:
        """Load SQL keywords for the current dialect"""
        base_keywords = [
            'SELECT', 'FROM', 'WHERE', 'JOIN', 'INNER JOIN', 'LEFT JOIN', 
            'RIGHT JOIN', 'FULL OUTER JOIN', 'ON', 'GROUP BY', 'HAVING',
            'ORDER BY', 'LIMIT', 'OFFSET', 'INSERT', 'UPDATE', 'DELETE',
            'CREATE', 'DROP', 'ALTER', 'TABLE', 'INDEX', 'VIEW', 'PROCEDURE',
            'FUNCTION', 'TRIGGER', 'DATABASE', 'SCHEMA', 'WITH', 'AS',
            'CASE', 'WHEN', 'THEN', 'ELSE', 'END', 'IF', 'EXISTS', 'NOT',
            'AND', 'OR', 'IN', 'BETWEEN', 'LIKE', 'IS', 'NULL', 'DISTINCT',
            'UNION', 'ALL', 'INTERSECT', 'EXCEPT', 'MINUS'
        ]
        
        # Add dialect-specific keywords
        if self.dialect == SQLDialect.MYSQL:
            base_keywords.extend(['REPLACE', 'IGNORE', 'DUPLICATE KEY'])
        elif self.dialect == SQLDialect.POSTGRESQL:
            base_keywords.extend(['RETURNING', 'ILIKE', 'SIMILAR TO'])
        elif self.dialect == SQLDialect.MSSQL:
            base_keywords.extend(['TOP', 'IDENTITY', 'OUTPUT'])
            
        return base_keywords
    
    def _load_functions(self) -> List[str]:
        """Load SQL functions for the current dialect"""
        base_functions = [
            'COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'COALESCE', 'ISNULL',
            'CONCAT', 'SUBSTRING', 'LENGTH', 'UPPER', 'LOWER', 'TRIM',
            'ROUND', 'ABS', 'CEIL', 'FLOOR', 'NOW', 'DATE', 'YEAR', 'MONTH'
        ]
        
        if self.dialect == SQLDialect.MYSQL:
            base_functions.extend(['IFNULL', 'GROUP_CONCAT', 'CURDATE'])
        elif self.dialect == SQLDialect.POSTGRESQL:
            base_functions.extend(['STRING_AGG', 'EXTRACT', 'AGE'])
        elif self.dialect == SQLDialect.MSSQL:
            base_functions.extend(['ISNULL', 'DATEDIFF', 'GETDATE'])
            
        return base_functions
    
    def format_query(self, sql: str, indent_size: int = 4) -> str:
        """Format SQL query with proper indentation and capitalization"""
        if not sql.strip():
            return sql
            
        # Remove extra whitespace and normalize line endings
        sql = ' '.join(sql.split())
        
        # Split into tokens
        tokens = self._tokenize(sql)
        
        # Format tokens
        formatted_lines = []
        indent_level = 0
        current_line = ""
        
        for i, token in enumerate(tokens):
            token_upper = token.upper()
            
            # Handle major keywords that should start new lines
            if token_upper in ['SELECT', 'FROM', 'WHERE', 'GROUP BY', 'HAVING', 
                              'ORDER BY', 'UNION', 'INSERT', 'UPDATE', 'DELETE']:
                if current_line.strip():
                    formatted_lines.append(' ' * (indent_level * indent_size) + current_line.strip())
                    current_line = ""
                
                if token_upper in ['GROUP BY', 'ORDER BY']:
                    current_line = token_upper + " "
                else:
                    current_line = token_upper + " "
            
            # Handle JOIN keywords
            elif 'JOIN' in token_upper:
                if current_line.strip():
                    formatted_lines.append(' ' * (indent_level * indent_size) + current_line.strip())
                current_line = token_upper + " "
            
            # Handle commas in SELECT
            elif token == ',' and any(line.strip().startswith('SELECT') for line in formatted_lines[-3:]):
                current_line += token
                formatted_lines.append(' ' * ((indent_level + 1) * indent_size) + current_line.strip())
                current_line = ""
            
            # Handle regular tokens
            else:
                if token_upper in self.keywords:
                    current_line += token_upper + " "
                elif token_upper in self.functions:
                    current_line += token_upper
                else:
                    current_line += token + " "
        
        # Add the last line
        if current_line.strip():
            formatted_lines.append(' ' * (indent_level * indent_size) + current_line.strip())
        
        return '\n'.join(formatted_lines)
    
    def _tokenize(self, sql: str) -> List[str]:
        """Tokenize SQL string into keywords, identifiers, and operators"""
        # Simple tokenization - splits on whitespace and common SQL operators
        pattern = r'(\s+|,|\(|\)|;|=|<|>|<=|>=|<>|!=|\+|\-|\*|\/)'
        tokens = re.split(pattern, sql)
        return [token for token in tokens if token and not token.isspace()]
    
    def validate_query(self, sql: str) -> List[str]:
        """Basic SQL syntax validation"""
        errors = []
        sql_upper = sql.upper()
        
        # Check for basic syntax errors
        if sql_upper.count('(') != sql_upper.count(')'):
            errors.append("Mismatched parentheses")
        
        if sql_upper.count("'") % 2 != 0:
            errors.append("Unclosed string literal")
        
        # Check for SELECT without FROM (except for certain cases)
        if 'SELECT' in sql_upper and 'FROM' not in sql_upper:
            if not any(func in sql_upper for func in ['NOW()', 'CURRENT_', 'USER']):
                errors.append("SELECT statement missing FROM clause")
        
        # Check for GROUP BY with aggregate functions
        if 'GROUP BY' in sql_upper:
            select_part = sql_upper.split('FROM')[0]
            has_aggregate = any(func + '(' in select_part for func in ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN'])
            if not has_aggregate:
                errors.append("GROUP BY used without aggregate functions in SELECT")
        
        return errors
    
    def get_optimization_suggestions(self, sql: str) -> List[OptimizationSuggestion]:
        """Analyze SQL and provide optimization suggestions"""
        suggestions = []
        sql_upper = sql.upper()
        lines = sql.split('\n')
        
        # Check for SELECT *
        if 'SELECT *' in sql_upper:
            suggestions.append(OptimizationSuggestion(
                type="column_selection",
                severity="medium",
                message="SELECT * can be inefficient",
                suggestion="Specify only the columns you need instead of using SELECT *"
            ))
        
        # Check for missing WHERE clause in UPDATE/DELETE
        if ('UPDATE' in sql_upper or 'DELETE' in sql_upper) and 'WHERE' not in sql_upper:
            suggestions.append(OptimizationSuggestion(
                type="missing_where",
                severity="high",
                message="UPDATE/DELETE without WHERE clause",
                suggestion="Always use WHERE clause with UPDATE/DELETE to avoid modifying all rows"
            ))
        
        # Check for LIKE with leading wildcard
        like_pattern = r'LIKE\s+[\'"][%].*[\'"]'
        if re.search(like_pattern, sql_upper):
            suggestions.append(OptimizationSuggestion(
                type="inefficient_like",
                severity="medium",
                message="LIKE with leading wildcard can't use indexes",
                suggestion="Consider full-text search or avoid leading wildcards when possible"
            ))
        
        # Check for NOT IN with possible NULLs
        if 'NOT IN' in sql_upper:
            suggestions.append(OptimizationSuggestion(
                type="not_in_nulls",
                severity="low",
                message="NOT IN can behave unexpectedly with NULL values",
                suggestion="Consider using NOT EXISTS or explicitly handle NULL values"
            ))
        
        # Check for implicit joins (comma-separated tables)
        from_clause_match = re.search(r'FROM\s+([^WHERE^GROUP^ORDER^HAVING^LIMIT]+)', sql_upper)
        if from_clause_match:
            from_clause = from_clause_match.group(1)
            if ',' in from_clause and 'JOIN' not in from_clause:
                suggestions.append(OptimizationSuggestion(
                    type="implicit_join",
                    severity="medium",
                    message="Implicit joins using comma syntax",
                    suggestion="Use explicit JOIN syntax for better readability and performance"
                ))
        
        # Check for ORDER BY without LIMIT
        if 'ORDER BY' in sql_upper and 'LIMIT' not in sql_upper:
            suggestions.append(OptimizationSuggestion(
                type="order_without_limit",
                severity="low",
                message="ORDER BY without LIMIT can be expensive on large datasets",
                suggestion="Consider adding LIMIT if you don't need all rows sorted"
            ))
        
        return suggestions
    
    def get_query_info(self, sql: str) -> Dict[str, any]:
        """Get basic information about the query"""
        sql_upper = sql.upper()
        
        # Determine query type
        query_type = "UNKNOWN"
        if sql_upper.strip().startswith('SELECT'):
            query_type = "SELECT"
        elif sql_upper.strip().startswith('INSERT'):
            query_type = "INSERT"
        elif sql_upper.strip().startswith('UPDATE'):
            query_type = "UPDATE"
        elif sql_upper.strip().startswith('DELETE'):
            query_type = "DELETE"
        elif sql_upper.strip().startswith('CREATE'):
            query_type = "CREATE"
        elif sql_upper.strip().startswith('DROP'):
            query_type = "DROP"
        elif sql_upper.strip().startswith('ALTER'):
            query_type = "ALTER"
        
        # Count tables referenced
        table_keywords = ['FROM', 'JOIN', 'UPDATE', 'INTO']
        tables = set()
        
        for keyword in table_keywords:
            if keyword in sql_upper:
                # Simple table extraction (won't catch all cases)
                pattern = keyword + r'\s+(\w+)'
                matches = re.findall(pattern, sql_upper)
                tables.update(matches)
        
        return {
            "query_type": query_type,
            "estimated_tables": len(tables),
            "table_names": list(tables),
            "has_subquery": '(' in sql and ('SELECT' in sql_upper[sql.find('('):]),
            "line_count": len(sql.split('\n')),
            "character_count": len(sql)
        }


def main():
    parser = argparse.ArgumentParser(
        description="SQL Query Formatter & Optimizer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python sql_formatter.py -f query.sql
  python sql_formatter.py -q "SELECT * FROM users WHERE id = 1"
  python sql_formatter.py -f query.sql --dialect mysql --optimize
  echo "SELECT * FROM users" | python sql_formatter.py --stdin --validate
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('-f', '--file', help='SQL file to format')
    input_group.add_argument('-q', '--query', help='SQL query string to format')
    input_group.add_argument('--stdin', action='store_true', help='Read from stdin')
    
    # Output options
    parser.add_argument('-o', '--output', help='Output file (default: stdout)')
    parser.add_argument('--indent', type=int, default=4, help='Indentation size (default: 4)')
    
    # Formatting options
    parser.add_argument('--dialect', choices=[d.value for d in SQLDialect], 
                       default='generic', help='SQL dialect (default: generic)')
    parser.add_argument('--no-format', action='store_true', 
                       help='Skip formatting, only validate/optimize')
    
    # Analysis options
    parser.add_argument('--validate', action='store_true', 
                       help='Validate SQL syntax')
    parser.add_argument('--optimize', action='store_true', 
                       help='Show optimization suggestions')
    parser.add_argument('--info', action='store_true', 
                       help='Show query information')
    
    # Misc options
    parser.add_argument('--version', action='version', version='SQL Formatter 1.0.0')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Verbose output')
    
    args = parser.parse_args()
    
    # Read input SQL
    if args.file:
        try:
            with open(args.file, 'r') as f:
                sql = f.read()
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.query:
        sql = args.query
    elif args.stdin:
        sql = sys.stdin.read()
    
    if not sql.strip():
        print("Error: No SQL query provided", file=sys.stderr)
        sys.exit(1)
    
    # Initialize formatter
    try:
        dialect = SQLDialect(args.dialect)
    except ValueError:
        print(f"Error: Unknown dialect '{args.dialect}'", file=sys.stderr)
        sys.exit(1)
    
    formatter = SQLFormatter(dialect)
    
    # Validate if requested
    if args.validate:
        errors = formatter.validate_query(sql)
        if errors:
            print("Validation Errors:")
            for error in errors:
                print(f"  [X] {error}")
            print()
        else:
            print("[OK] SQL validation passed")
            print()
    
    # Show optimization suggestions if requested
    if args.optimize:
        suggestions = formatter.get_optimization_suggestions(sql)
        if suggestions:
            print("Optimization Suggestions:")
            for suggestion in suggestions:
                severity_icon = {"low": "[INFO]", "medium": "[WARN]", "high": "[CRITICAL]"}
                icon = severity_icon.get(suggestion.severity, "[NOTE]")
                print(f"  {icon} {suggestion.type.upper()}: {suggestion.message}")
                print(f"       -> {suggestion.suggestion}")
            print()
        else:
            print("[OK] No optimization suggestions")
            print()
    
    # Show query info if requested
    if args.info:
        info = formatter.get_query_info(sql)
        print("Query Information:")
        print(f"  Type: {info['query_type']}")
        print(f"  Tables: {info['estimated_tables']} ({', '.join(info['table_names'])})")
        print(f"  Has subquery: {'Yes' if info['has_subquery'] else 'No'}")
        print(f"  Lines: {info['line_count']}")
        print(f"  Characters: {info['character_count']}")
        print()
    
    # Format SQL (unless disabled)
    if not args.no_format:
        try:
            formatted_sql = formatter.format_query(sql, args.indent)
            
            # Output result
            if args.output:
                with open(args.output, 'w') as f:
                    f.write(formatted_sql)
                if args.verbose:
                    print(f"Formatted SQL written to {args.output}")
            else:
                print("Formatted SQL:")
                print("-" * 40)
                print(formatted_sql)
        except Exception as e:
            print(f"Error formatting SQL: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == '__main__':
    main()