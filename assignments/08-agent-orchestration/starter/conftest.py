import pytest
import main

@pytest.fixture(autouse=True)
def isolated_db(tmp_path):
    original_db = main.DB_PATH
    test_db = tmp_path / "test_recipes.db"
    main.DB_PATH = test_db
    main.init_db()
    yield
    main.DB_PATH = original_db
