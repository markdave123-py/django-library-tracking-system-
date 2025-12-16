import random

# Create a list of 10 random numbers between 1 and 20.
rand_list = random.sample(range(1, 21), 10)

#Filter Numbers Below 10 (List Comprehension)
list_comprehension_below_10 = [n for n in rand_list if n < 10]

# filter Numbers Below 10 (Using filter)
list_comprehension_below_10 = list(filter(lambda n: n < 10, rand_list))