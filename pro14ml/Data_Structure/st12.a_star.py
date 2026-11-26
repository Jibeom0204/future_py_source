"""
A* 알고리즘은 출발 노드에서 목표노드까지의 최단 경로를 빠르게 찾는 그래프 탐색 알고리즘이다
다익스트라 알고리즘에 목표지점까지의 추정비용(휴리스틱)을 더해 탐색 범위를 줄입니다.

핵심 공식
각 노드의 우선순위는 평가 함수 f(n)으로 결정함
f(n)=g(n)+h(n)
g(n): 출발 노드에서 현재 노드 n까지의 실제 이동 비용
h(n): 현재 노드n에서 목표노드까지의 추정 비용(휴리스틱, 예: 맨해튼 거리, 유클리드 거리)

동작 방식
1. 출발 노드를 열린 목록에 넣고 시작
2. 열린 목록에서 f(n)값이 가장 작은 노드를 선택
3. 해당 노드가 목표 노드면 탐색을 종료하고 경로를 반환
4. 목표가 아니면 현재 노드를 닫힌 목록으로 옮기고 인접 이동 가능 노드의 g,h,f값을 계산해
열린 목록에 추가하거나 갱신함
5. 목표에 도달하거나 열린 목록이 빌 때까지 2~4단계를 반복
"""
import heapq
def astarFunc(graph,start,goal,h):
    pq=[(h[start],0,start)] # (f=g+h, g, 현재노드). 시작노드 초기화
    dist={start:0} # g(n)저장
    parent={} # 최단 경로 트리 복원을 위한 부모 노드 기록 

    while pq:
        f,g,u=heapq.heappop(pq) # 가장 유망한 노드를 꺼내 탐색노드로 사용. f값이 가장 작은 노드를 꺼냄
        # f값이 가장 작다= 실제이동 비용과 휴리스틱(추정비용)의 합이 가장 작은 것
        # u=현재노드
        # g=출발노드->현재노드의 실제 비용

        if u==goal: # 현재 노드(u)가 목표값에 도달하면
            break

        for v,w in graph[u]: # 현재노드(u)와 연결된 v 탐색. w는 그래프에 있는 가중치('C',4)
            new_g=g+w # 시작점에서 현재점 + 다음노드까지의 실제 비용
            if v not in dist or new_g<dist[v]: # 아직 방문 안했거나, 더 짧은 경로 발견 시
                dist[v]=new_g # v까지의 최단 실제 비용 갱신
                parent[v]=u # v로 오기 직전 노드를 u로 기록
                heapq.heappush(pq, (new_g + h[v], new_g, v)) # f=g+h값으로 큐에 삽입. #  pq=[(h[start],0,start)] # (f=g+h, g, 현재노드) 이 값을 초기화
    
    # 경로 복원
    path=[goal] # 목표 노드부터 역방향
    while path[-1] != start: # 맨 마지막 값이 시작지점이 아닐 때
        path.append(parent[path[-1]]) # 맨 마지막 값인 D부터 큐에 삽입된다
    path.reverse() # 역순정렬로 A부터 출력할 수 있게
    return path,dist[goal] #최단경로와 총 비용 반환


graph={ # 무방향 형태
    'A':[('B',1),('C',4)], # A에서BC로 가는 가중치 간선
    'B':[('A',1),('C',1),('D',2)],
    'C':[('A',4),('B',1),('D',3)],
    'D':[('B',2),('C',3)]
}

heuristic = {'A':3, 'B':2, 'C':1,'D':0} # 휴리스틱 h(n): 목표 D까지의 예상비용
path,cost=astarFunc(graph,'A','D',heuristic)

print('A* 경로: ', path)
print('총 비용: ', cost)