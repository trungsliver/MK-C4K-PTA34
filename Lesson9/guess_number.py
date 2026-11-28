#  Đề bài: Tạo Mysterious Game
    # Yêu cầu: tạo ra 1 số đặc biệt để đoán (random)
    # Người chơi cần nhập đến khi nào đoán đúng số đặc biệt thì dừng game

import random
number = random.randint(1, 100)  # Tạo số đặc biệt ngẫu nhiên từ 1 đến 100

count = 1
guess = int(input("Hãy đoán một số từ 1 đến 100: "))  # Người chơi nhập số đoán đầu tiên

while guess != number:  # Vòng lặp tiếp tục cho đến khi người chơi đoán đúng số đặc biệt
    if guess < number:
        print("Số bạn đoán nhỏ hơn số đặc biệt. Hãy thử lại.")
    else:
        print("Số bạn đoán lớn hơn số đặc biệt. Hãy thử lại.")
    
    count += 1  # Tăng số lần đoán lên 1
    guess = int(input("\nHãy đoán một số từ 1 đến 100: "))  # Người chơi nhập số đoán tiếp theo

print(f"Chúc mừng! Bạn đã đoán đúng số đặc biệt {number} sau {count} lần đoán.")