from system_manager import SystemManager

def main():
    system_manager = SystemManager()
    query_text = "Children playing in the park"
    flags = {}  # Placeholder for any flags you want to pass
    result = system_manager.handle_request(query_text, flags)
    print(result)

if __name__ == "__main__":
    main()
