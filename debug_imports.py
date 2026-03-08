try:
    from backend.main import app
    print("Backend import successful")
except Exception as e:
    import traceback
    traceback.print_exc()
