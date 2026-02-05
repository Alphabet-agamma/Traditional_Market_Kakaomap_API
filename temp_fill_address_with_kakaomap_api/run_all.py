import subprocess

scripts = [
    "code1.py",
    "code2.py",
    "code3.py",
]

processes = []

for script in scripts:
    p = subprocess.Popen(["python", script])
    processes.append(p)

# 모든 스크립트 종료 대기
for p in processes:
    p.wait()