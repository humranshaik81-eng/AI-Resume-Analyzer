# Personal Information

name = "Humran Shaik"
age = 20
course = "B.Tech"
project = "AI Resume Analyzer"

print("Developer :", name)
print("Age       :", age)
print("Course    :", course)
print("Project   :", project)
user_name = input("Enter your name: ")

print("Welcome", user_name)
age = int(input("Enter your age: "))

print("Next year your age will be:", age + 1)
age = int(input("Enter your age: "))

if age >= 18:
    print("You are eligible to vote.")
else:
    print("You are not eligible to vote.")

ats_score = int(input("Enter ATS Score: "))

if ats_score >= 90:
    print("Excellent Resume ⭐")

elif ats_score >= 75:
    print("Good Resume 👍")

elif ats_score >= 50:
    print("Needs Improvement 📈")

else:
    print("Poor Resume ❌")
    print("\nPrinting Welcome Message 5 Times\n")

for i in range(5):
    print("Welcome to AI Resume Analyzer")
    print("\nNumbers\n")

for number in range(10):
    print(number)