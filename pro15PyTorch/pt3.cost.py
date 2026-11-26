# 비용함수(cost function): 모델의 예측값과 실제값의 차이(오차)를 수치화하여 모델 성능 평가
# 최적의 w,b를 찾기 위해 역전파(backpropagation)로 계산(경사 하강법). 최소제곱법 사용x
"""
최소제곱법(전통적 ML 모델)
예측값과 실제값의 오차 제곱합이 최소가 되도록 모델의 파라미터를 구하는 방법.

경사하강법(DeepLeaning  모델에서 사용)
손실 함수의 기울기를 계산하여 파라미터를 반복정로 갱신하는 최적화 알고리즘.

        # 
        # 경사하강법: 현재 위치의 기울기(gradient) 반대 방향으로 파라미터(가중치)를 조금씩 움직임
        # ■ 기울기의 반대 방향
        # 1. 이차함수에서 꼭짓점의 대칭축을 기준으로 좌우의 한 포인트에서 계산을 시작
        # 2. 최적의 파라미터를 찾기 위해, cost(전체 손실, loss는 개별 데이터 하나)를 최소화하기 위해
        # 기울기가 0이 되는 지점을 찾음. 꼭짓점과 맞는 지점.
        # 3. 이차함수 왼쪽에서 시작했을 때 꼭짓점 위치로 찾는다면 오른쪽으로,
        # 오른쪽에서 시작했을 때 꼭짓점 위치로 찾는다면 왼쪽으로 이동함

        # gradient: 현재 기울기
        # gradient 초기화 => 현재 데이터(미니배치)에서 발생한 오차의 기울기만 구할 수 있음. 정확한 가중치 파악 가능
        # 초기화 안하면=> 다음 배치에 현재 배치의 기울기까지 합산되어 잘못된 방향으로 가중치가 업데이트
        # 
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'
# 로컬에서 파이토치 쓸 때 시각화 바로 꺼짐 현상 방지
# -> OpenMP런타임 중복 우회

# 1. 비용구하기 - numpy+mathtkdyd
import math
import numpy as np

real=np.array([10,9,3,2,11]) # 실제값, 정답값
# pred=np.array([11,5,2,4,3]) # 모델 예측값, 실제값과 차이가 큰 경우(w,b 신뢰도 낮을 때)cost :  17.2
pred=np.array([10,8,3,4,10]) # 모델 예측값, 실제값과 차이가 작은 경우(w,b 신뢰도 높을 때)cost :  1.2

cost=0

for i in range(len(real)): # real의 길이 크기만큼 돌림=5번.
    # MSE(평균제곱오차)직접계산: 예측값과 실제값의 차이를 제곱하여 평균
    cost += math.pow(pred[i]-real[i],2) # 1번 째에 11-10의 제곱
    # 2번째에 5-9의 제곱...
    print("손실 cost",cost)
print('cost : ',cost/len(real))

print('\n============최적의 W(weighter, 가중치) 얻기 이해============')
import torch
import matplotlib.pyplot as plt
import koreanize_matplotlib


# 선형회귀모델 수식 만들기: hypothesis = w*x+b
# 여기서는 w를 자동으로 학습시키는 것이 아니라 직접 변경하며 각 w에서 cost의 변화 확인
x=torch.tensor([1,2,3,4,5],dtype=torch.float32) # feature
y=torch.tensor([1,2,3,4,5],dtype=torch.float32) # label(class)
b=0 # bias는 편의상 0

w_val=[] #가중치
cost_val=[] # 손실값

for i in range(-30,50):
    feed_w = i*0.1 # 0.1은 learning Rate(학습율)
    hypothesis = feed_w * x+b # hypothesis = w * x+b
    cost=torch.mean(torch.square(hypothesis-y)) #MSE(비용함수 계산)

    cost_val.append(cost.item())s
    w_val.append(feed_w)
    print(f'{i}: cost:{cost.item()}, weight:{feed_w}')

# w에 따른 cost 변화 시각화
plt.plot(w_val,cost_val,marker='o')
plt.xlabel('w(가중치)')
plt.ylabel('cost(손실, 비용)')
plt.title('가중치 w변화에 대한 비용함수 cost')
plt.grid()
plt.show()