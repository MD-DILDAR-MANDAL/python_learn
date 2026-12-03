names = ["akash", "uthrishar", "gwmsar"]
print(names)

print(names[0])
print(f"Hi , {names[0]}")

print(names[1])
print(f"Hi, {names[1]}")

print(names[2])
print(f"Hi, {names[2]}")

del names[0]
print(names)

guest = ["a", "b", "c", "d"]
print(guest)
not_available_guest = guest.pop(2)

print(guest)
print(not_available_guest)
guest[0] = "g"
guest.insert(2, "e")
print(guest)
guest.append("f")
print(guest)

removed_guest = guest.pop()
print(guest)
print(removed_guest)

removed_guest = guest.pop()
print(guest)
print(removed_guest)

removed_guest = guest.pop()
print(guest)
print(removed_guest)


del guest[0]
del guest[0]
print(guest)

location = ["kamrup", "baksa", "nalbari", "chirang", "kokrajhar", "nagaon"]
print(location)
print(sorted(location))

location.reverse()
print(location)

location.sort(reverse=True)
print(location)
print(len(location))
