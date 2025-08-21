# -*-- coding: UTF-8 --*-
#!/usr/bin/python
# Filename: finally.py

import time

try:
	_f = open('poem.txt')
	while True:	# our usual file-reading idiom
		line = _f.readline()
		if len(line) == 0:
			break
		print(line, end = '')
		time.sleep(2) # To make sure it runs for a while
except KeyboardInterrupt:
	print('!! You cancelled the reading from the file.')
finally:
	_f.close()
	print('(Cleanig up: closed the file)')
