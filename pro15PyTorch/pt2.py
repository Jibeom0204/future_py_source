# 연산자와 기본 함수_ PyTorqch 관련
import torch
import numpy as np
x=torch.tensor(7)
y=torch.tensor(13)

if x>y:
    result1=torch.add(x,y)
else:
    result1=torch.subtract(x,y)

print(result1)

if x>5: # 텐서 타입에도 if 수식 적용가능
    result2="good"
elif x>9:
    result2="nice"
else:
    result2='ok'
print(result2)

print("\n========관계 연산========")
print(torch.eq(torch.tensor(1),torch.tensor(2))) # eq: =
print(torch.ne(torch.tensor(1),torch.tensor(2))) # ne: !=
print(torch.lt(torch.tensor(1),torch.tensor(2))) # lt: <
print(torch.gt(torch.tensor(1),torch.tensor(2))) # gt: >
print(torch.ge(torch.tensor(1),torch.tensor(2))) # ge: >=

print("\n========논리연산========")
print(torch.logical_and(torch.tensor(True),torch.tensor(False)))
print(torch.logical_or(torch.tensor(True),torch.tensor(False)))
print(torch.logical_not(torch.tensor(True)))

print("\n========유일값: Unique========")
kbs=torch.tensor([1,2,2,3,2])
val=torch.unique(kbs)
print("val: ",val)
val,idx=torch.unique(kbs,return_inverse=True)
print("val: ",val)
print("idx: ",idx) # index 반환

print('\n========차원하강 reduce========')
ar=torch.tensor([[1.,2.],[3.,4.]])
print(torch.mean(ar).item()) #2.5. item()은 요소값이 1개일때만 쓸 수 있음
#원소가 1개인 tensor에서 실제 파이썬 데이터릉 얻을 떄 쓴다

# print(torch.mean(ar,dim=0).item()) # 이러면 오류
print(torch.mean(ar,dim=0).numpy()) # 각 열 평균
print(torch.mean(ar,dim=1).numpy()) # 각 행 평균
# 원래 2행 2열인데 차원을 떨어뜨려서 출력

print(torch.max(ar).item()) # 리턴하는 결과값 수가 1개니까 item()
# 리턴하는 결과값 수가 복수면 numpy()


print('\n========reshape========')
t=np.array([[[0,1,2],[3,4,5],[6,7,8],[9,10,11]]])
print(t.shape) #(1, 4, 3)
t_tensor=torch.tensor(t) # Numpy 배열을 tensor로 변경
print(t_tensor.shape) # torch.Size([1, 4, 3])
print(torch.reshape(t_tensor,shape=(12,)))
print(torch.reshape(t_tensor,shape=(2,6)))
print(torch.reshape(t_tensor,shape=(-1,6))) # 행 개수 자동 결정
print(torch.reshape(t_tensor,shape=(2,-1))) # 열 개수 자동 결정

print('\n========squeeze: 차원축소(shape에서 크기가 1인 차원을 제거)========')
print(torch.squeeze(t_tensor)) #(1, 4, 3) 에서 1면을 제거
print(torch.squeeze(t_tensor).shape) #torch.Size([4, 3])

t2=np.array([[[0],[3],[6],[9]]])
t2_tensor=torch.tensor(t2)
print("\nt2",t2_tensor.shape) # ([1, 4, 1])
print(torch.squeeze(t2_tensor)) # tensor([0, 3, 6, 9])
print(torch.squeeze(t2_tensor).shape) # torch.Size([4]). 크기 1 삭제


print('\n========unsqueeze: 차원확대========')
tarr=torch.tensor([[1,2,3],[4,5,6]])
print(tarr.shape) # torch.Size([2, 3])

sbs=torch.unsqueeze(tarr,dim=0)
print("dim=0 ",sbs.shape) #torch.Size([1, 2, 3])
print(sbs.numpy(),'\n') 

sbs=torch.unsqueeze(tarr,dim=1)
print("dim=1",sbs.shape) #torch.Size([2, 1, 3])
print(sbs.numpy(),'\n') 
sbs=torch.unsqueeze(tarr,dim=2)
print("dim=2",sbs.shape) #torch.Size([2, 3, 1])
print(sbs.numpy(),'\n') 

sbs=torch.unsqueeze(tarr,dim=-1) # 마지막 위치에 새 차원 추가
print("dim=-1",sbs.shape) #torch.Size([2, 3, 1])
print(sbs.numpy(),'\n') 


print('\n========type 변환: 자료형 변환========')
num=torch.tensor([1,2,3])
print(num,num.dtype) #torch.int64
num2=num.to(torch.float32)
print(num2,num2.dtype) #torch.float32

print('\n========Tensor 합치기_torch.cat(이어붙이기), torch.stack(쌓기)========')
t1=torch.tensor([1,2,3])
t2=torch.tensor([4,5,6])

cat_res=torch.cat((t1,t2),dim=0)
print("cat: 이어붙이기 ",cat_res) #tensor([1, 2, 3, 4, 5, 6])

stack_res=torch.stack((t1,t2),dim=0)
print("stack 쌓기 ",stack_res) #tensor([[1, 2, 3],
                               #        [4, 5, 6]])