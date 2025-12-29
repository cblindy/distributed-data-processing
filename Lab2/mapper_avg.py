import sys

for line in sys.stdin:
	line = line.strip()
	student_id, subject, grade = line.split(',')
	print(f"{student_id}\t{grade}")
