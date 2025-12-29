import sys

current_student = None
total = 0
count = 0

for line in sys.stdin:
	line = line.strip()
	student_id, grade = line.split('\t')
	grade = float(grade)

	if current_student == student_id:
		total += grade
		count += 1
	else:
		if current_student is not None:
			avg = total / count
			print(f"{current_student}\t{avg:.2f}")
		current_student = student_id
		total = grade
		count = 1

	if current_student is not None:
		avg = total / count
		print(f"{current_student}\t{avg:.2f}")
