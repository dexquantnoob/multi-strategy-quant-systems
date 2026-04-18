import pandas as pd

import quantlib.data_utils as du
import quantlib.general_utils as gu

df, instruments = du.get_sp500_df() # we managed to integrate this into a driver
df = du.extend_dataframe(traded=instruments, df=df)
# We recognize that loading data from the Yahoo Finance API is time consuming.
# We waht to store python objects, and we do this by using 'pickle' technique
# Let's attempt at pickling the df and instruments
# Note that we can pickle most Python objects.

#gu.save_file("./data/data.obj", (df, instruments))

# We see that in the data folder, we have successfully managed to store 
# or pickle a python object with the file path ./data/data.obj
# Let us now load it

df, instruments = gu.load_file("./data/data.obj")
print(df, instruments) # we can now retrieve the object without spending so much time

# consider the imports, import data and import general_utils, as well 
# we would be able to import pandas from any where, because because pandas is installed as a module in our environment
# however, the libraries data, and general_utils would not be accessible to us outside the main root folder

# we want to create our own private python code library
# lets do that now
# do note that you should create a virtual environment! this is the best programming pracitce and you want to keep separate dependencies
# for different projects by setting up PYTHON VIRTUAL ENVIRONMENTS

# we are just going to demonstrate in our main environment, but do note it is best done in a separate
# environment pertaining to this course of another env of your choice

# lets access the code library from our main server