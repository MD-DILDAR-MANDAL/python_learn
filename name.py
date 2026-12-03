name = "ada lovelace"
print(name)
print(name.title())
print(name.upper())
print(name.lower())

first = "ada"
last = "lovelace"
fullname = f"{first} {last}"
print(f"\tfn: {fullname}")
print(f"\nhello, {fullname.title()}!")


favorite_language = "  python       "

print(favorite_language)
print(favorite_language.rstrip())
print(favorite_language.lstrip())
print(favorite_language.strip())

nostarch_url = "https://nostarch.com"
simple_url = nostarch_url.removeprefix("https://")
print(simple_url)
