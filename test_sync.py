import os
import time

def create_test_file():
    public_dir = "./public"
    if not os.path.exists(public_dir):
        os.makedirs(public_dir)
    
    filename = f"test_{int(time.time())}.txt"
    filepath = os.path.join(public_dir, filename)
    
    print(f"Creating test file: {filepath}")
    with open(filepath, "w") as f:
        f.write("test content")
    
    print("File created. Check bot logs for message confirmation.")

if __name__ == "__main__":
    create_test_file()
