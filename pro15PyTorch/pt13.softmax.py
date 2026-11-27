"""
다항분류 : soft max
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import koreanize_matplotlib

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split

# Softmax함수: 다중 클래스에서 입력값(로짓)0과 1 사이의 확률값으로 변환
# softmax(x_i) = exp(x_i) / sum(exp(x))

def softmaxFunc(a):
    c=np.max(a)
    exp_a=np.exp(a-c) # [0.12, 2.34, 4.0] - 4
    # 최대값을 다른 수에서 빼고 지수 계산 -> 최대값 안빼면 숫자가 너무 커져서 오버플로우 가능
    # -> 0.12-4=-3.88, 2.34-4=-1.66, 4-4=0 각 결과를 2.71828 에 제곱함
    sum_exp_a=np.sum(exp_a)
    return exp_a/ sum_exp_a

data=np.array([0.12, 2.34, 4.0])
print(softmaxFunc(data))#[0.01705566 0.15703715 0.82590719] 값 다 더하면 1

# 예제 데이터 직접 작성
np.random.seed(42)
torch.manual_seed(42)
np.set_printoptions(suppress=True,precision=3)
print()

xdata=np.random.random((1000,12)).astype(np.float32) #astype: 파이토치 모델의 기본가중치랑 타입 맞추기
ydata=np.random.randint(5,size=(1000,)) # 무작위 정수 하나짜리 1000개 1차원 배열
print(xdata[:2])
print(ydata[:2])
# [[0.375 0.951 0.732 0.599 0.156 0.156 0.058 0.866 0.601 0.708 0.021 0.97 ] => 3으로 분류. 1000행 12열
#  [0.832 0.212 0.182 0.183 0.304 0.525 0.432 0.291 0.612 0.139 0.292 0.366]] => 2로 분류
# [3 2]

x_tensor= torch.tensor(xdata,dtype=torch.float32)
y_tensor= torch.tensor(ydata,dtype=torch.long)
# ★★nn.CrossEntropyLoss의 label(결과값)의 타입은 Long으로 지정되어있음★★
print("x_tensor 결과",x_tensor.shape) #x_tensor 결과 torch.Size([1000, 12])
print("y_tensor 결과",y_tensor.shape,'\n') #y_tensor 결과 torch.Size([1000])

# 다항 분류 모델 정의=다중 클래스 분류 -> 선택지가 3개 이상
class MultiClassClassifier(nn.Module):
    def __init__(self):
        super().__init__()

        self.net=nn.Sequential(
            nn.Linear(12,32),
            nn.ReLU(),

            nn.Linear(32,16),
            nn.ReLU(),

            nn.Linear(16,5),
        )

    def forward(self,x):
        return self.net(x)

model=MultiClassClassifier()
print(model)
# MultiClassClassifier(
#   (net): Sequential(
#     (0): Linear(in_features=12, out_features=32, bias=True)
#     (1): ReLU()
#     (2): Linear(in_features=32, out_features=16, bias=True)
#     (3): ReLU()
#     (4): Linear(in_features=16, out_features=5, bias=True)
#   )
# )

"""
이항분류와 다항분류 비교=========
구분                    이항 분류               다항분류
입력데이터(x)           2차원(N,features)       2차원(N,features)   <==N: 입력데이터 개수
모델 툴력               2차원(N,1)              2차원(N,C)  <== C: 분류할 클래스 개수
정답데이터(y)           2차원(N,1)              1차원(N)
Label 자료형            torch.tensor32          torch.long
손실함수                BCEWithLogistisLoss()   CrossEntropyLoss()
활성화함수              Sigmoid                 Softmax
"""

logits=model(x_tensor)
print(torch.softmax(logits,dim=1).shape)
prob=torch.softmax(logits,dim=1)
print("prob shape: ",prob.shape)
print(torch.argmax(prob,dim=1).shape) # 무슨 기능?

criterion=nn.CrossEntropyLoss()
optimizer=optim.Adam(model.parameters(),lr=0.001)

# 모델 학습
EPOCHS=500
BATCH_SIZE=32 # 모델에 한번에 32개씩 데이터 넣음

history={"loss":[], "accuracy":[]}
data_size=len(x_tensor)
for epoch in range(EPOCHS):
    model.train()
    indices=torch.randperm(data_size)# index를 shuffling

    epoch_loss_sum=0 #  바퀴당 손실 합
    epoch_correct=0
    epoch_total=0

    for start in range(0,data_size,BATCH_SIZE):
        batch_idx=indices[start:start+BATCH_SIZE]
        x_batch=x_tensor[batch_idx]
        y_batch=y_tensor[batch_idx]

        logits=model(x_batch)
        loss=criterion(logits,y_batch) #criterion=nn.CrossEntropyLoss(): 다항 분류 손실함수 클래스
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        epoch_loss_sum+=loss.item()* x_batch.size(0) # loss누적
        pred_class=torch.argmax(logits, dim=1) #  예측 클래스. argmax(): 최대값을 만드는 입력값 

        epoch_correct+=(pred_class==y_batch).sum().item()
        epoch_total += y_batch.size(0) #  for start in range(0,data_size,???? 무슨 의미지
        # size(0) size는 파이토치에서만 사용. y는 열 밖에 없어서 0넣으면 배치의 0번째 차원은 항상 '데이터의 개수(배치 크기)

    epoch_loss = epoch_loss_sum / epoch_total
    epoch_acc=epoch_correct/epoch_total
    history["loss"].append(epoch_loss)
    history["accuracy"].append(epoch_acc)
    print(f'Epoch {epoch+1:04d} / {EPOCHS},  loss{epoch_loss:.4f}, accuracy:{epoch_acc:.4f}')

# 모델 평가
model.eval()

with torch.no_grad():
    logits=model(x_tensor)
    loss=criterion(logits,y_tensor).item()
    pred_class=torch.argmax(logits, dim=1)
    acc=(pred_class==y_tensor).float().mean().item()

print('모델 평가 결과: ',[loss,acc])

# 시각화
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(12,4))

ax1.plot(history['loss'])
ax1.set_title('loss')
ax1.set_xlabel('epoch')
ax1.set_ylabel('loss')
ax1.grid(True)

ax2.plot(history['accuracy'])
ax2.set_title('accuracy')
ax2.set_xlabel('epoch')
ax2.set_ylabel('accuracy')
ax2.grid(True)

plt.show()