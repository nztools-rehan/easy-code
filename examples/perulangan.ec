note Perulangan di Easy Code
fix limit = 3

repeat 3
    show "Hello!"

each fruit in ["apple", "banana", "cherry"]
    if fruit == "banana"
        skip
    show fruit

set n = 0
while true
    n = n + 1
    if n > limit
        stop
    show "n =", n
