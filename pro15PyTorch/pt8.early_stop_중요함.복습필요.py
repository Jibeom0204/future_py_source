# 딥러닝으로 다중 선형회귀-autompg dataset 사용
# 조기 종료의 이해: loss에 성능이 어느 순간 개선되지 않을 때 학습
# 불필요한 학습을 줄이고 Overfitting을 방지하기 위한 방법 중 하나
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'

# 단순 선형회귀 모델
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import koreanize_matplotlib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split

from sklearn.datasets import load_diabetes
from torch.utils.tensorboard import SummaryWriter

# 재현성 설정
torch.manual_seed(123) # 파이토치의 값 고정
np.random.seed(123) # 넘파이 값 고정

#data loading
datas=pd.read_csv("https://raw.githubusercontent.com/pykwon/python/refs/heads/master/testdata_utf8/auto-mpg.csv",na_values="?")
print(datas.head(2))
del datas['car name']
print(datas[datas.isna().any(axis=1)]) # 결측치 제거
datas=datas.dropna()
print(datas.isna().sum())

# 편의상 일부 컬럼 제거
datas.drop( # 판다스 명령어
    ['cylinders', 'displacement', 'acceleration', 'model year', 'origin'],
    axis='columns', inplace=True
)

print(datas.head(1))
#     mpg  horsepower  weight
# 0  18.0       130.0    3504

#train/test spilit 직접 작성_샘플링으로 처리
train_dataset=datas.sample(frac=0.7,random_state=123)
test_dataset=datas.drop(train_dataset.index) # 인덱스는 제거
print("학습 데이터셋\n",train_dataset[:1], train_dataset.shape,'\n') # 모델 학습에 참여함
print("시험 데이터셋\n",test_dataset[:1], train_dataset.shape,'\n') # 모델 학습에 참여하지 않음

# 표준화 계산: (요소값 - 평균) / 표준편차
train_stat= train_dataset.describe() 
#데이터프레임이나 시리즈의 주요 통계량을 요약. 기본적으로 결측치(NaN)는 제외하고 계산
train_stat.pop('mpg') # mpg는 종속변수니까 따로 빼두기
print("종속변수 제거 함\n",train_stat,'\n')
train_stat=train_stat.transpose()
print("표준화 된 학습 데이터셋\n",train_stat,'\n\n')

def stdscale_func(x):
    return (x-train_stat['mean']) / train_stat['std']

# train 데이터 표준화
st_train_data=stdscale_func(train_dataset)
st_train_data=st_train_data.drop(['mpg'], axis='columns')
print("학습 데이터 표준화\n",st_train_data[:3],'\n')

# test 데이터 표준화
st_test_data=stdscale_func(test_dataset)
st_test_data=st_test_data.drop(['mpg'], axis='columns')
print("시험 데이터 표준화\n",st_test_data[:3],'\n')

#label 분리
train_label= train_dataset.pop('mpg')
print("학습 데이터 결과 분리\n",train_label[:3])
test_label= test_dataset.pop('mpg')
print("시험 데이터 결과 분리\n",test_label[:3],'\n')

# tensor로 변환. grad_ 작성해야 자동미분 할 수 있는데 왜 안씀? -> 뭐 때문에?
x_data=torch.tensor(st_train_data.values, dtype=torch.float32)
y_data=torch.tensor(train_label.values, dtype=torch.float32).view(-1,1) # 2차원 텐서로 변경

# 이건 모델을 완성하기 전에 사용 안함. 신경쓰지 말 것
x_test=torch.tensor(st_test_data.values, dtype=torch.float32)
y_test=torch.tensor(test_label.values, dtype=torch.float32).view(-1,1) # 2차원 텐서로 변경

dataset=TensorDataset(x_data,y_data) # 데이터 합쳐주기

# train => train / validation으로 split 
dataset_size=len(dataset) # 사이즈
vali_size=int(dataset_size*0.2) #사이즈에 0.2만
train_size=dataset_size-vali_size

train_subset,vali_subset=random_split(
    dataset,[train_size,vali_size],
    generator=torch.Generator().manual_seed(123)
)
print(f'전체 데이터셋:{len(dataset)}, 학습 데이터셋:{len(train_subset)}, 검증 데이터셋:{len(vali_subset)}')  # 274 220 54
# len(train_subset), len(vali_subset) 둘 다 학습에 참여
# 그러나 경사하강법,gradient에 vali_subset 54개는 참여하지 않음 -> w,b 갱신에 54개는 영향을 주지 않음

# DataLoader 생성 -> 얘의 역할? 배치 사이즈만큼 데이터를 나눠서 모델에게 넣어줌
batch_size=32 # 32개씩 끊어서 학습

test_dataset=TensorDataset(x_test,y_test)

train_loader=DataLoader(train_subset,batch_size=batch_size, shuffle=True)
vali_loader=DataLoader(vali_subset,batch_size=batch_size, shuffle=False)
test_loader=DataLoader(test_dataset,batch_size=batch_size, shuffle=False)
print(f'학습 데이터 로드: {len(train_loader)}, 검증 데이터 로드: {len(vali_loader)}, 테스트 데이터 로드: {len(test_loader)}')

# 모델 정의
class MpgModel(nn.Module):
    # 방법 1
    def __init__(self):
        super().__init__() # 부모 생성자 가져오기
        # layer 정의: Fully Connecter Layer: 완전 연결층: 모든 노드와 연결함 -> 나중에 과적합 발생할 수 있어서 처리법 배움
        self.hidden_layer1=nn.Linear(2,32) # feature 2(마력,무게)개 입력받고 32개로 배출
        self.hidden_layer2=nn.Linear(32,16) # 배출된 32개 넘겨받고 16개로 나감
        self.output_layer=nn.Linear(16,1) # 최종 종속 변수에 대한 개수만 받기. mpg 1개
    #                   layer1     layer2
    #   input        |----■ -------|--■
    #     ■(마력) ---|----■        |--■       output_layer(숫자 하나로 나가면 Regression)
    #     ■(무게)    |----■        |--■           ■       (숫자 여러개로 나가면 soft max로 확률로 계산)
    #                |----■*8      |--■*4
        self.relu=nn.ReLU() # 활성화 함수. 위에 작성한 각각의 노드에 적용

        # 방법 2
        # self.net=nn.Sequential( # 선언과 동시에 각 노드에 사용되는 활성화 함수를 처리해줌
        #     nn.Linear(2,32),
        #     nn.ReLU(),
        #     nn.Linear(32,16),
        #     nn.ReLU(),
        #     nn.Linear(16,1))
        
    # 방법 1
    def forward(self,inputs):
        # model.foward()를 안해도 되는 이유. nn.Module에 내장된 __call__로 호출됨.
        # 183번줄pred=model(x_batch) -> x_batch가 inputs으로 들어가 자동호출됨

        # 데이터 흐름 정의: 순전파(forward propagation)
        net=self.hidden_layer1(inputs)#inputs: 처음 입력값. 여기서는 weight,horsepower
        net=self.relu(net)
        net=self.hidden_layer2(net) #net. 이전의 네트워크를 받아옴
        net=self.relu(net)
        outputs=self.output_layer(net)
        return outputs
    
        # 방법 2
        # def forward(self,inputs): # 위에 주석 달아놓은 방식에 연결됨
        #     return self.net(inputs) # 선언과 동시에 각 노드에 사용되는 활성화 함수를 처리해주는 방식과 연동


model=MpgModel()# 모델에 인스턴스 -> 클래스를 실체화 하여 객체 생성
print(model)
print("전체 파라미터 수: ", sum(p.numel() for p in model.parameters()
                         if p.requires_grad))


# 손실함수와 옴티마이저 정의
criterion=nn.MSELoss()
optimizer=optim.Adam(model.parameters(), lr=0.001)
mae_metrix=nn.L1Loss() # 절대 평균 오차( 모델 성능 평가지표로 사용)

# 모델 학습: epoch 마다 loss와 mae를 기록, 조기종료 구현
def train_modelFunc(model,train_loader,vali_loader,
    criterion,optimizer,epochs=5000,patience=10):
    #patience=10: 검증 손실이 않을 때 기다리는 epoch 수. 같은 값 10번 나올 때까지 참음0.
    history={
        "loss":[],"mae":[],"vali_loss":[],"vali_mae":[],
    }

    # 조기종료 관련 변수
    best_vali_loss=float('inf') # 가장 낮은 검증 손실 저장용
    best_model_state=None       # 최적 모델의 상태 저장
    best_epoch=0
    wait=0                      # 성능이 개선되지 않은 연속 횟수

    for epoch in range(epochs): #5000바퀴 돌기
        model.train() # 모델 학습모드로 전환
        train_loss_sum=0 # 각 배치의 로스 누적
        train_mae_sum=0 # 각 배치의 mae 누적. mae: 절대 평균 오차

        # DataLoder에서 데이터를 배치단위로 가져옴
        for x_batch,y_batch in train_loader: # 배치 크기 32. 학습모드니까 train Loder로.
            pred=model(x_batch)              # 예측값 계산(순전파). x_batch가 Module을 호출
            loss=criterion(pred, y_batch)    # 손실값 계산. pred:예측값,  ■■ y_batch: 실제값 ■■
            # 원래는 학습 이후에 검증하는데 validation을 사용해 학습 도중에 검정함
            optimizer.zero_grad()            # 이전 gradient 초기화
            loss.backward()                  # 역전파. 거꾸로 돌려주기만 함
            optimizer.step()                 # 실제 연산은 얘가 함. 파라미터 계산(weight, bias)

            # 배치별 평균 loss에 샘플 수를 곱해 누적. 마지막 배치의 데이터 수가 다를 수 있기 때문
            train_loss_sum += loss.item()*len(x_batch)

            # mae 계산은 평가 지표이므로 Gradient 계산은 X
            with torch.no_grad():
                mae=mae_metrix(pred,y_batch)
            train_mae_sum+=mae.item()*len(x_batch)

        # 1개의 epoch에서 전체 샘플 기준 평균 loss, mae 계산
        train_loss=train_loss_sum/len(train_loader.dataset)
        train_mae=train_mae_sum/len(train_loader.dataset)

        ####################################################################
        # 학습 도중 모델 검증: validation data 사용
        model.eval() # 검증/평가 모드로 전환
        vali_loss_sum=0
        vali_mae_sum=0

        # 검증이므로 파라미터 갱신 안함(grdient 계산 X)
        """
        경사하강법: 현재 위치의 기울기(gradient) 반대 방향으로 파라미터(가중치)를 조금씩 움직임
        ■ 기울기의 반대 방향
        1. 이차함수에서 꼭짓점의 대칭축을 기준으로 좌우의 한 포인트에서 계산을 시작
        2. 최적의 파라미터를 찾기 위해, cost(전체 손실, loss는 개별 데이터 하나)를 최소화하기 위해
        기울기가 0이 되는 지점을 찾음. 꼭짓점과 맞는 지점.
        3. 이차함수 왼쪽에서 시작했을 때 꼭짓점 위치로 찾는다면 오른쪽으로,
        오른쪽에서 시작했을 때 꼭짓점 위치로 찾는다면 왼쪽으로 이동함

        gradient: 현재 기울기
        gradient 초기화 => 현재 데이터(미니배치)에서 발생한 오차의 기울기만 구할 수 있음. 정확한 가중치 파악 가능
        초기화 안하면=> 다음 배치에 현재 배치의 기울기까지 합산되어 잘못된 방향으로 가중치가 업데이트
        """
        with torch.no_grad():
            for x_vali,y_vali in vali_loader:
                vali_pred=model(x_vali)
                vali_loss=criterion(vali_pred, y_vali)
                vali_mae=mae_metrix(vali_pred, y_vali)

                vali_loss_sum+=vali_loss.item() * len(x_vali)
                vali_mae_sum+=vali_mae.item() * len(x_vali)

        # 1개의 epoch에서 평균 validation loss, mae 계산
        vali_loss = vali_loss_sum /len(vali_loader.dataset)
        vali_mae = vali_mae_sum /len(vali_loader.dataset)
        ####################################################################

        # history에 학습 결과 기록
        history['loss'].append(train_loss)
        history['mae'].append(train_mae)
        history['vali_loss'].append(vali_loss)
        history['vali_mae'].append(vali_mae)
        
        if (epoch+1) % 10==0:
            print(f'Epoch [{epoch+1:5d}/{epochs}]'
                  f'loss: {train_loss:.5f}'
                  f'mae: {train_mae:.5f}'
                  f'vali_loss: {vali_loss:.5f}'
                  f'vali_mae: {vali_mae:.5f}'
                  )
        ####################################################################
        # 조기 종료 처리: train loss 보다는 validation loss를 기준으로 판단
        # 학습 중 특정 지표(여기서는 validation loss)가 개선되지 않으면 학습을 중단
        if vali_loss < best_vali_loss:
            best_vali_loss=vali_loss
            best_epoch=epoch+1

            import copy
            # state_dict() 모델의 파라미터 및 등록된 정보
            # 가장 좋은 모델의 상태를 복사해 저장 - deepcopy 사용
            best_model_state=copy.deepcopy(model.state_dict())
            wait = 0
        else:
            wait+=1 # 손실이 개선되지 않았으므로 누적
            if wait >=patience:
                print(f'\n !조기 종료 발생! {epoch+1}')
                break
        # for문 종료
        ####################################################################
    
    # 최적 모델의 파라미터 복원 : 조기 종료와 상관없이 가장 성능이 좋은 모델로 복원
    if best_model_state is not None:
        model.load_state_dict(best_model_state)

    print("학습 완료. 전체 학습 횟수: ",len(history['loss']))
    print("최적 Epoch: ", best_epoch, '\t최소 Validation loss: ',best_vali_loss)

    return history

# 모델 학습 호출
history=train_modelFunc(
    model,train_loader,vali_loader,
    criterion,optimizer,5000,10
)

# 모델 평가 함수(test dataset으로)
def evaluate_modelFunc(model,test_loader,criterion):
    model.eval() # 평가 모드로 전환
    test_loss_sum=0
    test_mae_sum=0

    predictions=[] # 배치별 실제값 저장
    actuals=[]

    with torch.no_grad():
        for x_batch, y_batch in test_loader:
            pred=model(x_batch)
            loss=criterion(pred,y_batch)
            mae=mae_metrix(pred,y_batch)

            test_loss_sum += loss.item() * len(x_batch)
            test_mae_sum += mae.item() * len(x_batch)

            predictions.append(pred)
            actuals.append(y_batch)

    # 전체 test 데이터에 대한 평균 MSE, MAE
    test_loss = test_loss_sum / len(test_loader.dataset)
    test_mae = test_mae_sum / len(test_loader.dataset)

    # torch.cat(): 여러 텐서를 기존 차원으로 연결. 배치별로 저장된 텐서를 하나의 텐서로
    pred_tensor=torch.cat(predictions, dim=0)
    actual_tensor=torch.cat(actuals, dim=0)
    return  (test_loss,test_mae,pred_tensor,actual_tensor) # ()생략가능

# 모델 평가 함수 호출
ev_loss,ev_mae,pred_tensor,actual_tensor=evaluate_modelFunc(
    model,test_loader,criterion
)


pre=pred_tensor.numpy().ravel()
actual=actual_tensor.numpy().ravel()

print("\n ========모델 평가 결과========")
print(f'MSE:{ev_loss}, \t RMSE:{np.sqrt(ev_loss)}, \t MAE(평균절대오차):{ev_mae}')
print(f'설명력:{r2_score(actual,pre)}\n')

# history 값을  Dataframe에 저장
histDF=pd.DataFrame(history)
histDF['epoch']=range(1,len(histDF)+1)
print(histDF.head(3))
print(histDF.tail(3))
print(histDF.columns)

# 검증 손실이 가장 낮았던 epoch은?
best_epoch=np.argmin(histDF['vali_loss'])+1
print('최적학습 횟수 : ', best_epoch)

# 모델학습 정보 시각화
def plt_history(histDF):
    best_epoch=histDF.loc[histDF['vali_loss'].idxmin(),'epoch']
    plt.figure(figsize=(10,8))

    plt.subplot(2,1,1) #MAE
    plt.plot(histDF['epoch'], histDF['mae'],label='train mae') # x축
    plt.plot(histDF['epoch'], histDF['vali_mae'],label='validation mae')
    
    # 최적 모델 시점 표시
    plt.axvline(x=best_epoch, color='r',linestyle='--',
                label=f'Best Epoch : {best_epoch}')
    plt.xlabel('Epoch')
    plt.ylabel('MAE[mpg]') # mpg에 대한 절대 오차
    plt.title('평균 절대 오차(MAE)')
    plt.legend()
    plt.grid(alpha=0.3)

    
    plt.subplot(2,1,2) #MSE
    plt.plot(histDF['epoch'], histDF['loss'],label='train loss') # x축
    plt.plot(histDF['epoch'], histDF['vali_loss'],label='validation loss')
    
    # 최적 모델 시점 표시
    plt.axvline(x=best_epoch, color='b',linestyle='--',
                label=f'Best Epoch : {best_epoch}')
    plt.xlabel('Epoch')
    plt.ylabel('MSE[mpg]') # mpg에 대한 제곱 오차
    plt.title('평균 제곱 오차(MSE)')
    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()

plt_history(histDF)


# 실제값과 예측값 비교 시각화 - 추세선(회귀선)
plt.figure(figsize=(7,7))
plt.scatter(actual,pre,alpha=0.7)
min_value=min(actual.min(),pre.min())
max_value=min(actual.max(),pre.max())

plt.plot([min_value,max_value], [min_value,max_value],
         'r--', label='예측값==실제값')
plt.xlabel('실제연비(mpg)')
plt.ylabel('예측연비(mpg)')
plt.axis('equal')
plt.legend()
plt.grid(alpha=0.3)
plt.show()

# 잔차(Residual) 분포 시각화
import seaborn as sns
residual = actual - pre
sns.histplot(residual, bins=20,kde=True)
plt.axvline(x=0,color='r',linestyle='--')
plt.xlabel('잔차')
plt.ylabel('빈도수')
plt.title('잔차분포')
plt.grid(alpha=0.3)
plt.show()

# 최적 모델의 파라미터 복원된 상태이므로 모델 저장 후 읽기=======
model_path = 'mpg_bestmodel.pth'
torch.save(model.state_dict(), model_path)
print('최적 모델 저장 완료 :',model_path)

# 저장된 모델 읽기
loaded_model = MpgModel() # 저장 시 사용한 모델괃 동일 구조 객체 생성
loaded_model.load_state_dict(torch.load(model_path,weights_only=True,map_location='cpu'))

# 예측을 위해 평가 모드로 전환
loaded_model.eval()
print('loaded_model : ',loaded_model)

# 기존 데이터로 예측
loaded_model.eval()
with torch.no_grad():
    pred_5=loaded_model(x_test[:5])

print("예측값:", pred_5.numpy().ravel())
print("실제값:", y_test[:5].numpy().ravel(),'\n\n')

# 새로운 데이터로 예측
new_data=pd.DataFrame({
    'horsepower':[111,155],
    'weight':[2222,4444]
})
print("표준화 전 '\n",new_data,'\n')

# 학습 시 표준화를 했으므로 새 자료도 표준화
new_st_data=stdscale_func(new_data)
print("표준화 후 '\n",new_st_data,'\n')

# 텐서로 변환
new_tensor=torch.tensor(new_st_data.values, dtype=torch.float32)
# torch.tensor()가 받는 입력은 리스트, 숫자, NumPy 배열 같은 형태
# .values를 붙여서 NumPy 배열로 바꾼 뒤 넣기

loaded_model.eval()
with torch.no_grad():
    new_pred=loaded_model(new_tensor)

print('새 값 예측 결과: ', new_pred.numpy().ravel())

# 새로운 데이터와 예측 결과를 함께 출력
new_data['예측연비(mpg)']=new_pred.numpy().ravel()
print(new_data)
