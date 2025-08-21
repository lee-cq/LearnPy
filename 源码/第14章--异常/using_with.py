# -*-- coding: UTF-8 --*-
#!/usr/bin/python
# Filename: using_with.py

with open("poem.txt") as _f:
	for line in _f:
		print(line,end='')
	
	
