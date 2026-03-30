# SQL Query Formatter & Optimizer

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A powerful CLI tool for formatting, validating, and optimizing SQL queries. Supports multiple SQL dialects and provides comprehensive analysis and performance suggestions.

## Features

- **🎨 SQL Formatting**: Beautiful, consistent formatting with customizable indentation
- **✅ Syntax Validation**: Detect common SQL syntax errors before execution
- **🚀 Performance Optimization**: Get actionable suggestions to improve query performance
- **🗄️ Multi-Dialect Support**: Works with MySQL, PostgreSQL, SQLite, SQL Server, Oracle, and generic SQL
- **📊 Query Analysis**: Detailed information about query structure and complexity
- **🔧 Flexible Input**: Read from files, command line, or stdin
- **📝 Multiple Output Formats**: Console output or save to file

## Installation

### Option 1: Direct Download
```bash
wget https://raw.githubusercontent.com/intruderfr/sql-query-formatter/main/sql_formatter.py
chmod +x sql_formatter.py
```

### Option 2: Clone Repository
```bash
git clone https://github.com/intruderfr/sql-query-formatter.git
cd sql-query-formatter
```

### Option 3: Using pip (if published to PyPI)
```bash
pip install sql-query-formatter
```

## Requirements

- Python 3.7 or higher
- No external dependencies (uses only Python standard library)

## Quick Start

### Format a SQL query from command line:
```bash
python sql_formatter.py -q "SELECT * FROM users WHERE id = 1"
```

### Format a SQL file:
```bash
python sql_formatter.py -f query.sql
```

### Format with validation and optimization:
```bash
python sql_formatter.py -f query.sql --validate --optimize
```

### Read from stdin:
```bash
echo "SELECT * FROM users WHERE name LIKE '%john%'" | python sql_formatter.py --stdin --dialect mysql
```

## Usage Examples

### Basic Formatting
```bash
# Format a simple query
python sql_formatter.py -q "select * from users where id=1"
```

**Output:**
```sql
SELECT *
FROM users
WHERE id = 1
```

### Advanced Formatting with Analysis
```bash
# Format with validation, optimization, and query info
python sql_formatter.py -f complex_query.sql --validate --optimize --info --dialect postgresql
```

**Sample Output:**
```
✅ SQL validation passed

Optimization Suggestions:
  ⚠️  COLUMN_SELECTION: SELECT * can be inefficient
     → Specify only the columns you need instead of using SELECT *
  💡 ORDER_WITHOUT_LIMIT: ORDER BY without LIMIT can be expensive on large datasets
     → Consider adding LIMIT if you don't need all rows sorted

Query Information:
  Type: SELECT
  Tables: 2 (users, orders)
  Has subquery: Yes
  Lines: 8
  Characters: 245

Formatted SQL:
----------------------------------------
SELECT users.name,
       users.email,
       COUNT(orders.id) AS order_count
FROM users
LEFT JOIN orders ON users.id = orders.user_id
WHERE users.created_at > '2023-01-01'
GROUP BY users.id, users.name, users.email
ORDER BY order_count DESC
```

### Dialect-Specific Formatting
```bash
# Format MySQL query with specific dialect
python sql_formatter.py -q "SELECT * FROM users WHERE name REGEXP '^[A-Z]'" --dialect mysql

# Format PostgreSQL query
python sql_formatter.py -q "SELECT * FROM users WHERE name ILIKE 'john%'" --dialect postgresql
```

## Command Line Options

### Input Options (required, choose one):
- `-f, --file FILE`: SQL file to format
- `-q, --query QUERY`: SQL query string to format  
- `--stdin`: Read from standard input

### Output Options:
- `-o, --output FILE`: Save formatted SQL to file (default: stdout)
- `--indent SIZE`: Indentation size in spaces (default: 4)

### Formatting Options:
- `--dialect {mysql,postgresql,sqlite,mssql,oracle,generic}`: SQL dialect (default: generic)
- `--no-format`: Skip formatting, only validate/optimize

### Analysis Options:
- `--validate`: Validate SQL syntax
- `--optimize`: Show optimization suggestions
- `--info`: Show query information and statistics

### Other Options:
- `-v, --verbose`: Verbose output
- `--version`: Show version information
- `-h, --help`: Show help message

## Supported SQL Dialects

| Dialect | Keywords | Functions | Special Features |
|---------|----------|-----------|------------------|
| **MySQL** | REPLACE, IGNORE, DUPLICATE KEY | IFNULL, GROUP_CONCAT, CURDATE | MySQL-specific syntax |
| **PostgreSQL** | RETURNING, ILIKE, SIMILAR TO | STRING_AGG, EXTRACT, AGE | PostgreSQL extensions |
| **SQL Server** | TOP, IDENTITY, OUTPUT | ISNULL, DATEDIFF, GETDATE | T-SQL features |
| **SQLite** | Standard SQL keywords | Standard functions | SQLite compatibility |
| **Oracle** | Standard + Oracle keywords | Oracle functions | Oracle-specific syntax |
| **Generic** | ANSI SQL keywords | Standard SQL functions | Universal compatibility |

## Optimization Categories

The tool provides suggestions in several categories:

### 🔍 **Query Structure**
- Inefficient SELECT * usage
- Missing WHERE clauses in UPDATE/DELETE
- Implicit joins vs explicit JOINs

### ⚡ **Performance**
- Inefficient LIKE patterns with leading wildcards
- ORDER BY without LIMIT on large datasets
- Subquery optimization opportunities

### 🛡️ **Best Practices**
- NULL handling in NOT IN clauses
- Proper use of aggregate functions
- Index-friendly query patterns

## Examples

### Example 1: Basic Query Cleanup
**Input:**
```sql
select*from users where id=1and status='active'
```

**Output:**
```sql
SELECT *
FROM users
WHERE id = 1
    AND status = 'active'
```

### Example 2: Complex Query with JOINs
**Input:**
```sql
select u.name,o.total from users u,orders o where u.id=o.user_id and o.date>'2023-01-01'order by o.total desc
```

**Output:**
```sql
SELECT u.name,
       o.total
FROM users u,
     orders o
WHERE u.id = o.user_id
    AND o.date > '2023-01-01'
ORDER BY o.total DESC
```

**Optimization Suggestion:**
```
⚠️  IMPLICIT_JOIN: Implicit joins using comma syntax
   → Use explicit JOIN syntax for better readability and performance
```

## Integration Examples

### GitHub Actions
```yaml
name: SQL Quality Check
on: [push, pull_request]
jobs:
  sql-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Format and validate SQL
        run: |
          python sql_formatter.py -f migrations/*.sql --validate --optimize
```

### Pre-commit Hook
```bash
#!/bin/bash
# .git/hooks/pre-commit
for file in $(git diff --cached --name-only | grep '\.sql$'); do
    python sql_formatter.py -f "$file" --validate
    if [ $? -ne 0 ]; then
        echo "SQL validation failed for $file"
        exit 1
    fi
done
```

### IDE Integration
Most editors can be configured to use external formatters:

**VS Code** (via tasks.json):
```json
{
    "label": "Format SQL",
    "type": "shell", 
    "command": "python",
    "args": ["sql_formatter.py", "-f", "${file}", "-o", "${file}"],
    "group": "build"
}
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
```bash
git clone https://github.com/intruderfr/sql-query-formatter.git
cd sql-query-formatter

# Run tests
python -m pytest tests/

# Format code
black sql_formatter.py

# Type checking
mypy sql_formatter.py
```

## Roadmap

- [ ] **Advanced Query Analysis**: Cost estimation and execution plan analysis
- [ ] **More Dialects**: Support for additional SQL dialects (Snowflake, BigQuery, etc.)
- [ ] **Configuration Files**: Support for .sqlformat config files
- [ ] **IDE Plugins**: Direct integrations for popular editors
- [ ] **Web Interface**: Browser-based SQL formatter
- [ ] **API Mode**: REST API for programmatic access
- [ ] **Batch Processing**: Format entire directories of SQL files

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Aslam Ahamed** - Full-Stack Developer & AI Automation Specialist  
📧 [aslamahamed47@gmail.com](mailto:aslamahamed47@gmail.com)  
🔗 [LinkedIn](https://linkedin.com/in/aslam-ahamed)  
🏢 Dubai, UAE 🇦🇪

---

⭐ **Star this repository if it helps you write better SQL!**