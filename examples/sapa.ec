note Program interaktif: tanya nama dan umur
name = ask "What is your name?"
age = ask "How old are you?"

fc greet(who)
    show "Hello,", who

call greet(name)

if age >= 17
    show "You are an adult"
elif age >= 13
    show "You are a teenager"
else
    show "You are a kid"
