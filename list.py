
item = ["4","4","5","3"]
item2=[4,"book",5,3]
print(item)

print(item[1])

print("flks " + item[-2])

#item.sort()
x = sorted(item)
print(x)

for y in item:
    print(y)

print(item2 == item)

x.remove("3")
print(item)
print(x[1:3])
print(x[::-1])

a = item.copy()
a.pop();
print(a)
print(item)


mylist = [1,2,3,4,5]
b=[x*x for x in mylist]
print(mylist)
print(b)

def my_function(*argsss):
    print("arg:  "+ argsss[0])

my_function("sdjfl","fsdj","fsae")

def my_function2(**kid):
  print("His last name is " + kid["lname"])

my_function2(fname = "Tobias", lname = "Refsnes") 

numbers = [3,4,3,2,5,2,5,3,3,4,5,3,6]

print(sorted(numbers,key=lambda x:x))


def add_cherry(func):
  def wrapper():
    func()
    print("With a cherry")
  return wrapper

@add_cherry
def cake():
   print("I am cake")

cake()

class chicken:
  def __init__(self,head,leg,body):
    self.head =head 
    self.leg = leg
    self.body = body 


c1 = chicken(1,2,1)
print(c1.head)
print(c1.leg)
print(c1.body)


class person:
   def __init__(self,name):
      self.name = name

   def greet(self):
      print("hello,my name is " + self.name)

p1=person("Emily")
p1.greet()

