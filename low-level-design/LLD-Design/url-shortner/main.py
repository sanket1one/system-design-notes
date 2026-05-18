from facade import UrlShortenerApp

def main():
    # Initialize the App Facade
    app = UrlShortenerApp()

    print("--- URL Shortener Demo ---")

    # 1. Shorten a URL
    long_url = "https://www.google.com/search?q=system+design+patterns"
    short_code = app.shorten_url(long_url)
    print(f"Long URL:  {long_url}")
    print(f"Short Code: {short_code}")

    # 2. Shorten with Custom Alias
    custom_code = app.shorten_url("https://github.com/google", alias="google-repo")
    print(f"Custom Code: {custom_code}")

    # 3. Expand URLs (and trigger analytics)
    print("\n--- Accessing URLs ---")
    print(f"Redirecting {short_code} to: {app.get_long_url(short_code)}")
    print(f"Redirecting {short_code} to: {app.get_long_url(short_code)}")
    print(f"Redirecting {custom_code} to: {app.get_long_url(custom_code)}")

    # 4. Check Analytics
    print("\n--- Analytics Stats ---")
    print(f"Stats for {short_code}: {app.get_stats(short_code)}")
    print(f"Stats for {custom_code}: {app.get_stats(custom_code)}")

if __name__ == "__main__":
    main()