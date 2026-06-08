# SpamShield AI Spam SMS Detector (V.1.0)

A python application that detects spam SMS messages, graphs spam data history and has a simple authentication system

**Overview**

This project was developed in June-July 2026. 

In an era of emerging cyber security threats, being able to indentify spam messages is becoming an increasingly critical skill in day to day life.
However, this process can be made easier through AI apps that use machine learning algorithms to detect spam messages.
The python application allows users to create an account, log in, delete an account and test SMS mesaages to see if they are spam messages or not.
Additionally, the application allows users to view a graph of the message history, enabling them to visualise their data.

**Features**

Register
Sign In
Delete Account
Classify Spam Message
Graph Message History 

**Dataset**

https://archive.ics.uci.edu/dataset/228/sms+spam+collection

Combination of the National University of Singapore (NUS) SMS Corpus and the defunct UK forum Grumbletext

**Tools**

Python 3.11 - language
Matplotlib - graphing
Scikit-Learn - machine learning model prediction, training 
Pandas - file handling and data management
Os - file organisation and path joining
Sys - data table creation trigger
Joblib - machine learning model storage
Sqlite3 - databse creation and handling

**How to Run**

Clone Repository
Install Dependencies : pip install matplotlib pandas scikit-learn joblib sqlite3
Run the script : python main.py

Or

Zip the "AI Spam SMS Detector" folder, install the dependencies and run it in your IDE

**Reflection**

This project was developed in June-July 2026, and was an exploration databases, machine learning and cyber security. 
From creating this project I learned how to use machine learning models to classify text through TF-IDF vectoriser and Multinomial NB. 
Furthermore, I upgraded my database and authentication skills by switching from using a csv database to a SQL database, which is more scalable and secure. 
Additionally, I refined my data visualisation skills through usage of matplotlib and improved my project structure logic by using the os library for organisation. 
However, some limitations of this project include insecure passwords, the fact that the user must enter the text (lack of automation) and that it uses a general data source for training. 
In the next version of this project, I plan to improve security by using encrypting methods such as hashing, increase automation through usage of oAuth clients to connect to gmail and will increase individual accuracy by training the ML model on user data as well.



