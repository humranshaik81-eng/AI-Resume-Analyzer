file = open("student.txt", "r")

content = file.read()

print(content)

file.close()
file = open("notes.txt", "w")

file.write("Today I learned File Handling.\n")
file.write("I am building AI Resume Analyzer.\n")

file.close()

print("File created successfully!")