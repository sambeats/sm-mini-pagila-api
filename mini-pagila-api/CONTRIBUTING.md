# Contributing to Mini-Pagila API

## Development Environment Setup

1. **Install Development Tools**
```powershell
poetry install --with dev
```

2. **Set Up Pre-commit Hooks**
```powershell
pre-commit install
```

## Code Style and Quality

We use several tools to maintain code quality:

1. **Black** for code formatting:
```powershell
poetry run black .
```

2. **Flake8** for style guide enforcement:
```powershell
poetry run flake8
```

3. **mypy** for static type checking:
```powershell
poetry run mypy .
```

4. **isort** for import sorting:
```powershell
poetry run isort .
```

## Database Migrations

### Creating New Migrations

1. Make changes to SQLModel models in `domain/models.py`
2. Create a new migration:
```powershell
alembic revision --autogenerate -m "description_of_changes"
```
3. Review the generated migration in `migrations/versions/`
4. Apply the migration:
```powershell
alembic upgrade head
```

### Rolling Back Migrations

```powershell
# Roll back one step
alembic downgrade -1

# Roll back to a specific version
alembic downgrade <revision_id>

# Roll back all migrations
alembic downgrade base
```

## Testing

### Running Tests

```powershell
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app --cov-report=html

# Run specific test file
poetry run pytest tests/test_specific.py

# Run tests with specific marker
poetry run pytest -m "integration"
```

### Writing Tests

1. Place tests in the `tests/` directory
2. Use pytest fixtures from `tests/conftest.py`
3. Follow the naming convention: `test_*.py` for test files
4. Use meaningful test names: `test_should_do_something_when_condition`
5. Use appropriate markers:
   ```python
   @pytest.mark.integration
   @pytest.mark.asyncio
   def test_something():
       pass
   ```

## Pull Request Process

1. Create a new branch for your feature/fix
2. Write tests for your changes
3. Ensure all tests pass and code quality checks succeed
4. Update documentation if needed
5. Create a pull request with a clear description
6. Address review comments

## Debugging

1. **VSCode Configuration**
Add to `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": [
                "app.main:app",
                "--reload",
                "--port",
                "8000"
            ],
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

2. **Using pdb/ipdb**
```python
import ipdb; ipdb.set_trace()
```

## Common Issues

### SQLModel/SQLAlchemy Version Conflicts
If you encounter SQLModel/SQLAlchemy conflicts:
```powershell
poetry add sqlmodel@latest sqlalchemy@latest
```

### Alembic Auto-generation Issues
1. Ensure your models are imported in `migrations/env.py`
2. Check database URL in `.env`
3. Clear alembic version table if needed:
```sql
DELETE FROM alembic_version;
```

### Poetry Environment Issues
1. Rebuild the environment:
```powershell
poetry env remove python
poetry install
```

2. Update dependencies:
```powershell
poetry update
```