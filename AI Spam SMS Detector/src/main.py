
import pandas as pd
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import joblib
import os
import matplotlib.pyplot as plt
import sys
import mailbox

#dataset used

'''SMS SPAM collection dataset from NUS uk'''

#features

'''confidence %
suspicious keyword highlighting
scam probability
phishing detection
message history'''


src_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(src_dir)

data_path = os.path.join(base_dir, "data", "spam_data.csv")
vectorizer_path = os.path.join(base_dir, "models", "vectorizer.pkl")
model_path = os.path.join(base_dir, "models", "spam_model.pkl")
database_path = os.path.join(base_dir, "data", "user_history.db")


def train_model() :

    df = pd.read_csv(data_path)

    message = df["message"]
    classification = df["label"]


    vectorizer = TfidfVectorizer(stop_words="english")

    message = vectorizer.fit_transform(message)

    model = MultinomialNB()
    model.fit(message,classification)

    prediction = model.predict(message)

    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)

    return model, vectorizer

def classify(text, model, vectorizer, current_user_id):

    suspicious_keywords = {
        "Finance": [
            "free money", "you won", "congratulations winner", "claim your prize",
            "lottery winner", "cash reward", "instant cash", "earn $",
            "make money fast", "get rich quick", "double your money",
            "no risk investment", "guaranteed income"
        ],
        "Phishing": [
            "verify account", "account suspended", "login required",
            "update your password", "security alert", "unusual activity",
            "confirm identity", "bank account locked", "urgent verification",
            "reset password", "apple id locked", "microsoft account issue", "payment failed"
        ],
        "Urgency": [
            "urgent", "immediate action required", "act now", "limited time",
            "expires today", "final notice", "within 24 hours", "don't miss out",
            "last chance", "respond immediately", "warning"
        ],
        "Fake Links/Contacts": [
            "click here", "follow link", "open this", "tap now", "http", "https",
            "bit.ly", "shorturl", "whatsapp me", "call now", "message us"
        ],
        "Social Engineering": [
            "trusted partner", "exclusive offer", "selected user", "special deal",
            "vip access", "secret opportunity", "confidential", "act discreetly", "insider deal"
        ]
    }

    score = 0


    if text.isupper():
        score += 1


    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    conn.commit()


    query = "SELECT message FROM user_history WHERE user_id = ?"
    df = pd.read_sql_query(query, conn, params=(current_user_id,))
    history_list = df["message"].tolist()


    for past_message in history_list:
        if text.strip().lower() == past_message.strip().lower():
            score += 2
            break


    chars = [
        "$", "¢", "£", "¤", "¥", "֏", "؋", "৲", "৳", "૱", "௹", "฿", "៛", "₠", "₡",
        "₢", "₣", "₤", "₥", "₦", "₧", "₨", "₩", "₪", "₫", "€", "₭", "₮", "₯", "₰",
        "₱", "₲", "₳", "₴", "₵", "₶", "₷", "₸", "₹", "₺", "₻", "₼", "₽", "₾", "₿",
        "★", "☆", "✦", "✧", "✶", "✷", "✸", "✹", "✺", "✹", "", "™", "®", "©",
        "!", "?", "%", "@", "#", "&", "*", "(", ")", "-", "_", "+", "=", "[", "]",
        "{", "}", "|", "\\", "/", "<", ">", "~", "^", "¡", "¿", "«", "»", "░", "▒",
        "▓", "█", "■", "◆", "▲", "▼", "▶", "◀", "➔", "➜", "➡", "➢", "➤", "✦", "❌",
        "🚨", "⚠️", "🔔", "📢", "📣", "💥", "🔥", "💯", "✨", "🌟", "⭐", "💰", "💵",
        "💵", "💸", "💳", "💎", "🤑", "👑", "📈", "🚀", "🛸", "🎯", "🎲", "🎰", "🏆",
        "🎁", "🎈", "🎉", "🥳", "🤫", "👀", "🕵️", "📱", "💻", "🔒", "🔓", "🔑", "🛡️",
        "💊", "🔞", "🍑", "🍆", "💦", "💋", "❤️", "💔", "👉", "👇", "✅", "❌", "🛑"
    ]

    for char in chars:
        if char in text:
            score += 1

    count = len(text.split())
    if count >= 3:
        score += 1
    elif score > 40:
        score += 1

    cats = []
    for category, items in suspicious_keywords.items():
        for word in items:

            if word.lower() in text.lower():
                score += 1
                print(f"Match found! '{word}' is in the '{category}' category.")
                cats.append(category)

    


    prediction = model.predict(vectorizer.transform([text]))[0]
    probability = model.predict_proba(vectorizer.transform([text]))[0][1]


    adjusted_probability = probability + (score * 0.02)
    if adjusted_probability > 1.0:
        adjusted_probability = 1.0
    adjusted_probability = (adjusted_probability * 100)


    cursor.execute("INSERT INTO user_history (user_id, message) VALUES (?, ?)", (current_user_id, text))
    conn.commit()
    conn.close()


    if prediction == "spam" or score >= 3:
        prediction_text = f"Incoming Message: {text} is likely a spam!!."
        categories = cats
        prob = adjusted_probability

        if prob > 20:
            print(prediction_text)
            print(f"Categories: {categories}")
            print(f"Probability : {round(prob, 2)}%")
            return prediction_text, score, categories, adjusted_probability
        else:
            prob = adjusted_probability
            print(f"Likely not a spam message. Probability : {round((100 - prob), 2)}%")
            return None
    else:
        prob = adjusted_probability
        print(f"Likely not a spam message. Probability : {round((100 - prob), 2)}%")
        return None
    

def get_valid_input(prompt, valid_options) :
   
    while True :
            
            choice = input(prompt)
    
            if choice in valid_options :
                return choice
            else :
                print(f"Invalid input, please choose from {valid_options}")

def register(username, password) :

  if not username or not password :
    print("username cannot be empty")


  conn = sqlite3.connect(database_path)
  cursor = conn.cursor()

  try :

    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    print("Rego sucessful, you can now login")

  except sqlite3.IntegrityError :

    print("Username alread taken, pick a different one")

  finally :

    conn.close()

def login(username,password) :

  conn = sqlite3.connect(database_path)
  cursor = conn.cursor()

  cursor.execute("SELECT id FROM users WHERE username = ? and password = ?", (username,password))
  user_row = cursor.fetchone()
  conn.close()

  if user_row :

    print(f"Welcome back {username}")
    return user_row[0]

  else :

    print("Invalid username or password, closing program")
    exit()

def delete_user(current_user_id) :

  conn = sqlite3.connect(database_path)
  cursor = conn.cursor()

  cursor.execute("DELETE FROM users WHERE id = ?", (current_user_id,))
  cursor.execute("DELETE FROM user_history WHERE user_id = ?", (current_user_id,))

  conn.commit()
  conn.close()


def plot_graph(model, vectorizer, current_user_id) :
   
   conn = sqlite3.connect(database_path)
   cursor = conn.cursor()


   cursor.execute("SELECT message FROM user_history WHERE user_id = ?", (current_user_id,))

   rows = cursor.fetchall()
   hist = [row[0] for row in rows]
   conn.close()

   count_ham = 0
   count_spam = 0

   for message in hist :

    prediction = model.predict(vectorizer.transform([message]))[0]

    if prediction == "spam" :

       count_spam += 1

    else : 

       count_ham += 1

    if count_ham == 0 and count_spam == 0 :
         print("No messages to display, please classify some messages first")
         return

    dataframe = pd.DataFrame({"spam": [count_spam], "ham": [count_ham]})

    dataframe.plot(kind="bar", color=["red", "green"])
    plt.title(f"Spam vs Ham Messages for User ID {current_user_id}")
    plt.xlabel("Message Type")
    plt.ylabel("Count")
    plt.show()

def main_menu(model,vectorizer) :

  print("Welcome to AI Spam SMS Detector App")

  print("1.Login\n2.Register\n3.Delete Account\n4.Exit")

  choice = get_valid_input(">", ["1", "2", "3", "4"])


  if choice == "1" :

    current_user_id = login(username = input("Enter Username : "), password = input("Enter Password : "))

    if current_user_id is not None :

      print("Enter text to classify, type 'graph' to view statistics, or type logout to exit")

      text = input(">")

      while text == "" :

        print("Please enter some valid text")
        text = input(">")

        if text != "" :

          break

      if text.lower() == "graph" :
        plot_graph(model, vectorizer, current_user_id)
      elif text.lower() == "logout" :
        print("Logging out...")
      else :   
        classify(text=text, model=model, vectorizer=vectorizer, current_user_id=current_user_id)
        

  elif choice == "2" :

    register(username=input("Enter Username : "),password=input("Enter Password : "))
    print("Registration Sucessful, Please Re-Run the Program to Classify a Message")

  elif choice == "3" :

    current_user_id = login(username=input("Enter Username : "), password=input("Enter Password : "))

    if current_user_id is not None :
      
      delete_user(current_user_id)
      print("Account deleted successfully.")
      exit()

  elif choice == "4" :

    print("Exiting program, goodbye!")
    exit()


model, vectorizer = train_model()

try:
   
    #save terminal screen
    original_stdout = sys.stdout

    #temperarily disable printing to terminal to avoid cluttering the output 
    sys.stdout = open(os.devnull, 'w')
    
    #classify a placeholder text to trigger creation of the user history database
    classify(text="placeholder text", model=model, vectorizer=vectorizer, current_user_id=0)

except Exception:

    pass

finally:
    
    #restore screen terminal printing
    sys.stdout = original_stdout

main_menu(model, vectorizer)


