# %%
import sqlite3

def init_db():
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            author TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()

init_db()
print("Database initialized.")

# %%
def add_to_favorites(quote):
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()

    # Prevent duplicate favorites
    cursor.execute("SELECT * FROM favorites WHERE text=?", (quote["text"],))
    exists = cursor.fetchone()

    if exists:
        print("⚠️ Quote already in favorites!")
    else:
        cursor.execute(
            "INSERT INTO favorites (text, author) VALUES (?, ?)",
            (quote["text"], quote["author"])
        )
        conn.commit()
        print("❤️ Added to favorites!")

    conn.close()

# %%
def get_favorites():
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT text, author FROM favorites")
    rows = cursor.fetchall()
    
    conn.close()
    
    if not rows:
        print("No favorites yet.")
    else:
        print("\n❤️ Your Favorite Quotes:\n")
        for i, row in enumerate(rows, 1):
            print(f"{i}. \"{row[0]}\" — {row[1]}")

# %%
import json

def save_last_quote(quote):
    with open("last_quote.json", "w") as f:
        json.dump(quote, f)

def load_last_quote():
    try:
        with open("last_quote.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return None

# %%
import random

quotes = [
    {"text": "Be yourself; everyone else is already taken.", "author": "Oscar Wilde"},
    {"text": "In the middle of difficulty lies opportunity.", "author": "Albert Einstein"},
    {"text": "Stay hungry, stay foolish.", "author": "Steve Jobs"},
    {"text": "The only way to do great work is to love what you do.", "author": "Steve Jobs"}
]

def get_random_quote():
    quote = random.choice(quotes)
    save_last_quote(quote)
    return quote

# %%
def display_quote(quote):
    print("\n" + "="*50)
    print(f"\"{quote['text']}\"")
    print(f"\n— {quote['author']}")
    print("="*50 + "\n")

# %%
last = load_last_quote()

if last:
    print("🔁 Restoring last viewed quote:")
    display_quote(last)
else:
    print("No previous quote found.")

# %%
def app_menu():
    while True:
        print("\n📱 Quote of the Day App")
        print("1. Get Random Quote")
        print("2. Add Last Quote to Favorites")
        print("3. View Favorites")
        print("4. Exit")

        choice = input("Select option: ")

        if choice == "1":
            global current_quote
            current_quote = get_random_quote()
            display_quote(current_quote)

        elif choice == "2":
            if 'current_quote' in globals():
                add_to_favorites(current_quote)
            else:
                print("⚠️ No quote selected yet.")

        elif choice == "3":
            get_favorites()

        elif choice == "4":
            print("👋 Exiting app.")
            break

        else:
            print("Invalid choice. Try again.")

# %%
app_menu()

# %%



