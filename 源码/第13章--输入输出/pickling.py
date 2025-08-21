#!/usr/bin/python
# Filename: pickling.py

import pickle

# the name of the file where we will store the object
shoplistfile = 'shoplist.data2'
# the list of things to buy
shoplist = ['apple','mango','carrot']
shoplist1= ['name','age','sex']

# Write to the file
_f = open(shoplistfile, 'wb')
pickle.dump(shoplist, _f) #dump the object to a file
pickle.dump(shoplist1, _f)
_f.close()

del shoplist # detroy the shoplist variable
del shoplist1

# Read back from the storage
with open(shoplistfile,'rb') as _f:
	while True:
		try:
			storedlist  = pickle.load(_f) # load the object from the file
		except EOFError:
			break
		print(storedlist)
