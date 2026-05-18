from facade import ChatApp

def main():
    # 1. Initialize the Chat Application (Facade)
    app = ChatApp()

    # 2. Register Users
    print("--- Registering Users ---")
    alice = app.register_user("u1", "Alice")
    bob = app.register_user("u2", "Bob")
    charlie = app.register_user("u3", "Charlie")

    # 3. Create a Group Chat
    print("\n--- Setting up Rooms ---")
    app.create_group_chat("r1", "Design Patterns Study Group")

    # 4. Users join the room
    app.join_room("u1", "r1")
    app.join_room("u2", "r1")
    app.join_room("u3", "r1")

    # 5. Send messages
    print("\n--- Messaging ---")
    
    print("Alice sends a message...")
    app.send_text_message("u1", "r1", "Hello everyone! Ready to discuss the Mediator pattern?")

    print("\nBob sends a message...")
    app.send_text_message("u2", "r1", "Hi Alice! Yes, I've just finished reading about it.")

    print("\nCharlie sends an image...")
    app.send_image_message("u3", "r1", "Check out this diagram!", "http://example.com/mediator.png")

if __name__ == "__main__":
    main()
