[返回指南](../README.md)

# 机试备考

[八个机试专题](#route) · [多组输入模板](#input) · [最短路题](../interview/data-structures.md#q-05-26)

先核对目标院校公开的语言、编译器和考试要求，再根据自己最容易丢分的环节选择练习。

## 三种练法

| 什么时候用 | 入口 | 一次练习怎么做 |
| --- | --- | --- |
| 看完题不知道用什么方法 | [力扣 Hot 100](https://leetcode.cn/studyplan/top-100-liked/) | 从一个薄弱专题选题。写代码前先说出要维护什么信息，做完后隔天关掉题解重写。 |
| 函数能写出来，整份程序总出错 | [AtCoder 历史比赛](https://atcoder.jp/contests/archive?lang=en) | 选一场 Beginner Contest，从前几题开始。自己读标准输入、组织输出，计时并记录第一次提交失败的原因。 |
| 想熟悉目标院校题型 | [PGCode 高校机试真题](https://pgcode.cn/) | 搜索学校与年份，留一套没做过的题模拟。题库收录情况与当年具体考试要求分开核实。 |

## 做一道能接上面试的题

从 A 到 C 有两种走法。直接走 A → C，费用为 10。绕道 A → B → C，两条边费用各为 1。所有边均为单向。

1. 如果只想经过最少的边，该怎么走？
2. 如果要让总费用最低，按 BFS 第一次到达 C 就停止，会发生什么？
3. 如果允许负边，你原先的算法还适用吗？

<details>
<summary>展开思路和反例</summary>

第一问选直达，只走一条边。BFS 按边数分层，所以最先发现 C 的路径正好满足要求。

第二问应走 A → B → C，费用为 2。直达费用为 10，说明最少边数和最小费用可能对应不同路径。非负权图可以用 Dijkstra，不能在第一次发现终点时就认定最优。

有负边时，经典 Dijkstra 的贪心保证不再成立。可以考虑 Bellman-Ford。如果能从起点经过负环再到达终点，且允许重复经过，费用就没有有限最小值。

</details>

再练一遍[最短路径口述题](../interview/data-structures.md#q-05-26)，试着在 30 秒内说出算法适用条件。

## 一次只记录一个关键错误

| 现象 | 最小反例 | 下次提交前检查 |
| --- | --- | --- |
| 样例通过，隐藏用例超时 | 长度相同但元素全相等，某种快排划分每次只缩小一个位置 | 估算最坏时间，检查重复元素处理 |
| 最短路答案偏大 | 上面的三点图 | 区分首次发现、入队和最终确定距离 |
| 本地输出正确，提交格式错误 | 两组输入连续出现 | 对照题意处理多组数据、空格、换行和状态重置 |

复盘时保留能重现问题的最小输入。第二天先跑这个输入，再独立重写。

<a id="route"></a>

## 八个机试专题

先按卡点选一项。想认题型可以做 [力扣 Hot 100](https://leetcode.cn/studyplan/top-100-liked/)，想练整段输入输出可选下列 AtCoder 练习，临近面试再用 [PGCode](https://pgcode.cn/) 查找目标院校的公开题目。平台题目需联网，下面的原创专项练习可以离线做，题意与示例均独立编写。

[数组与字符串](#ex-code-01) · [排序与二分](#ex-code-02) · [栈队列与哈希](#ex-code-03) · [树](#ex-code-04) · [图](#ex-code-05) · [贪心](#ex-code-06) · [动态规划](#ex-code-07) · [搜索回溯](#ex-code-08)

**先估代价**　n=100000 时，逐对扫描约有 50 亿对，n log₂n 约为 166 万。n=20 时，2ⁿ 约为 105 万，仍需乘上每个状态的工作量。10000×10000 的 32 位整数矩阵仅元素就约 381 MiB。按题目时限、内存和数据总量估算，记得加上输出、递归栈与容器开销。

以下短模板使用 C++17。把需要的函数放在 main 前。编号从 0 开始，图和树的输入已保证编号合法。采用的公共头文件如下。

```cpp
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <queue>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
```

<a id="ex-code-01"></a>

## 数组与字符串

**原创专项练习**　传感器用 1 表示在线、0 表示离线，求最长连续在线时长。题目问连续段，先想扫一遍时需要带到下一步的状态。

```cpp
int longestOn(const string& s) {
    int best = 0, run = 0;
    for (char c : s) {
        run = c == '1' ? run + 1 : 0;
        best = max(best, run);
    }
    return best;
}
```

**边界**　空串或 000 返回 0，0110111 返回 3。只在遇到 0 时更新答案会漏掉结尾。时间 O(n)，额外空间 O(1)。

**口述追问**　如果允许一处离线，窗口左端应在什么时候移动？　[练连续片段 · ABC122 B](https://atcoder.jp/contests/abc122/tasks/abc122_b?lang=en) · [复杂度](../interview/data-structures.md#q-05-01)

<a id="ex-code-02"></a>

## 排序与二分

**原创专项练习**　给定一批耗时，按升序排好。对阈值 x，返回第一个大于或等于 x 的位置，没有则返回数组长度。关键在于判断条件从假到真只变化一次。

```cpp
int firstAtLeast(const vector<int>& a, int x) {
    int lo = 0, hi = static_cast<int>(a.size());
    while (lo < hi) {                 // 候选区间 [lo, hi)
        int mid = lo + (hi - lo) / 2;
        if (a[mid] < x) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}
```

**边界**　对 [1,3,3,8] 查 3 得 1，查 9 得 4。空数组返回 0。返回长度时不能再取该位置的元素。先排序 O(n log n)，有序数组每次查找 O(log n)。

**口述追问**　如果要找最后一个小于 x 的位置，怎样判断它存在？　[练单调判断 · ABC146 C](https://atcoder.jp/contests/abc146/tasks/abc146_c?lang=en) · [标准库 lower_bound](https://en.cppreference.com/w/cpp/algorithm/lower_bound.html)

<a id="ex-code-03"></a>

## 栈、队列与哈希

**原创专项练习**　按顺序读事件编号，返回第一次重复出现的下标，没有则返回 −1。查是否见过用哈希，按逆序撤销用栈，按到达顺序移出用队列。

```cpp
int firstRepeat(const vector<int>& ids) {
    unordered_map<int, int> freq;
    for (int i = 0; i < static_cast<int>(ids.size()); ++i) {
        if (++freq[ids[i]] == 2) return i;
    }
    return -1;
}
```

**边界**　[7,4,4,7] 得 2，[0] 得 −1。这里记录的是后一个 4 的下标，不能遍历无序表找“最先”。散列良好时总时间期望 O(n)，最坏 O(n²)，空间 O(n)。

**口述追问**　只关心最近 k 次事件时，用什么顺序移除旧编号？频数降到零怎么办？　[练频次统计 · ABC091 B](https://atcoder.jp/contests/abc091/tasks/abc091_b?lang=en) · [栈与队列](../interview/data-structures.md#q-05-04) · [哈希冲突](../interview/data-structures.md#q-05-28)

<a id="ex-code-04"></a>

## 树

**原创专项练习**　给定一棵以 0 为根的树，children[u] 只列直接孩子。按边数求每个结点到根的深度。需要沿父子传状态时，先确认根和边的方向。

```cpp
vector<int> depths(const vector<vector<int>>& children) {
    if (children.empty()) return {};
    vector<int> d(children.size(), 0);
    queue<int> q;
    q.push(0);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : children[u]) {
            d[v] = d[u] + 1;
            q.push(v);
        }
    }
    return d;
}
```

**边界**　只有根时返回 [0]。0 连到 1、2，2 连到 3 时返回 [0,1,1,2]。若给的是无向边，必须跳过父结点或使用访问标记。时间与空间均为 O(n)。

**口述追问**　统计每棵子树的大小为什么更适合后序？链形树递归过深怎么办？　[练祖先关系 · ABC263 B](https://atcoder.jp/contests/abc263/tasks/abc263_b?lang=en) · [树的等价性质](../interview/discrete.md#q-09-11)

<a id="ex-code-05"></a>

## 图

**原创专项练习**　无权有向图中从 s 出发，求最少经过几条边能到各点，不可达记 −1。每步代价相同才可以用层数直接表示代价。

```cpp
vector<int> hops(const vector<vector<int>>& g, int s) {
    vector<int> d(g.size(), -1);
    if (s < 0 || s >= static_cast<int>(g.size())) return d;
    queue<int> q;
    d[s] = 0; q.push(s);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : g[u]) if (d[v] == -1) {
            d[v] = d[u] + 1;        // 入队时就标记
            q.push(v);
        }
    }
    return d;
}
```

**边界**　3 个点只有 0 → 1 和 1 → 0，从 0 出发得 [0,1,−1]。别把点数当边数，也别漏掉环和孤立点。邻接表时间 O(V+E)，额外空间 O(V)。

**口述追问**　怎样存前驱恢复一条路径？有非负但不等的边权时换什么方法？　[练路径恢复 · ABC168 D](https://atcoder.jp/contests/abc168/tasks/abc168_d?lang=en) · [三类最短路](../interview/data-structures.md#q-05-26)

<a id="ex-code-06"></a>

## 贪心

**原创专项练习**　预约区间为 [开始,结束)，开始严格小于结束。单个场地最多接多少场？每场价值相同，按结束早的优先，可以给剩余活动留出更多时间。

```cpp
int maxBookings(vector<pair<int, int>> a) {
    sort(a.begin(), a.end(), [](const auto& u, const auto& v) {
        return u.second < v.second;
    });
    int count = 0, last = 0;
    for (auto [l, r] : a) if (!count || l >= last) {
        ++count;
        last = r;
    }
    return count;
}
```

**边界**　[−2,0)、[0,2)、[−2,3) 最多选 2 场。首场允许负时间，首尾相接也能选。排序主导时间 O(n log n)，按值传参可能额外复制 O(n) 个区间。

**口述追问**　把最优解的首场换成结束最早的一场，为什么后面都能保留？如果每场收益不同呢？　[练区间决策 · ABC103 D](https://atcoder.jp/contests/abc103/tasks/abc103_d?lang=en) · [生成树中的贪心](../interview/data-structures.md#q-05-27)

<a id="ex-code-07"></a>

## 动态规划

**原创专项练习**　有一列带费用的检查点，从第一个走到最后一个，每步跨一格或两格，落到的点都付费，起点也计费。问最小总费用。到同一位置后的合法选择只与位置有关。

```cpp
long long minFee(const vector<int>& fee) {
    if (fee.empty()) return 0;
    if (fee.size() == 1) return fee[0];
    long long a = fee[0], b = a + fee[1];
    for (size_t i = 2; i < fee.size(); ++i) {
        long long c = min(a, b) + fee[i];
        a = b; b = c;
    }
    return b;
}
```

**边界**　[4] 得 4，[4,9] 得 13，[4,9,1] 得 5。不要把起点误设为免费，也不要在使用前覆盖上一状态。假设总和能用 long long 表示。时间 O(n)，额外空间 O(1)。

**口述追问**　如果需要输出所选位置，为什么只留两个数不够方便？　[练不同转移代价 · DP A](https://atcoder.jp/contests/dp/tasks/dp_a?lang=en) · [递归出口](../interview/data-structures.md#q-05-48)

<a id="ex-code-08"></a>

## 搜索与回溯

**原创专项练习**　从 0 到 n−1 中取 k 个不同编号，按升序组成一组，列出所有组合。限制下一次只考虑更大的编号，可以直接避免排列重复。

```cpp
void choose(int n, int k, int start, vector<int>& path,
            vector<vector<int>>& out) {
    int need = k - static_cast<int>(path.size());
    if (need == 0) { out.push_back(path); return; }
    for (int i = start; i <= n - need; ++i) {
        path.push_back(i);
        choose(n, k, i + 1, path, out);
        path.pop_back();              // 恢复到进入分支前的状态
    }
}
```

**边界**　非负小整数 n、k，从空路径和 start=0 开始。n=3、k=2 得 01、02、12。k=0 有一个空组合，k>n 无解。若 1≤k≤n，连同复制结果的时间为 O(k·C(n,k))，不计输出的递归及路径空间 O(k+1)。

**口述追问**　若要输出排列，为什么不能沿用递增下标？哪个状态需要撤销？　[练不重复路径 · ABC054 C](https://atcoder.jp/contests/abc054/tasks/abc054_c?lang=en) · [DFS 与 BFS](../interview/data-structures.md#q-05-25)

<a id="input"></a>

## 标准输入输出与多组数据

同一个小任务用两种语言各写一次。直到文件结束，每组先给非负整数 n 和整数 x，再给 n 个有符号 32 位整数。输出其中严格小于 x 的个数，每组占一行。有效输入满足 0 ≤ n ≤ 100000，换行和空格都能分隔数字。

**示例输入**

```text
5 3
3 1 3 0 5
0 1
3 -1
-1 -2 -3
```

**示例输出**

```text
2
0
2
```

**C++17**　配合本页公共头文件和 firstAtLeast 函数。每组重新建数组，重复阈值由左边界处理。只统计一次也可直接线性扫描，这里特意保留排序以便改成多次查询。

```cpp
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, x;
    while (cin >> n >> x) {
        if (n < 0 || n > 100000) return 1;
        vector<int> a(n);
        for (int& v : a) if (!(cin >> v)) return 1;
        sort(a.begin(), a.end());
        cout << firstAtLeast(a, x) << '\n';
    }
}
```

**Python 3**　按行读取后逐个产生整数，不假设一行装得下整组数据。输入应符合题目格式。

```python
import sys
from bisect import bisect_left

tokens = (int(v) for line in sys.stdin.buffer for v in line.split())
for n in tokens:
    x = next(tokens)
    a = sorted(next(tokens) for _ in range(n))
    print(bisect_left(a, x))
```

若首行明确给出组数 T，就先读 T，再循环 T 次。若题目以特定哨兵结束，要在**题目指定的条件**下停。调试信息不要写到标准输出。整行含空格的字符串需用 getline 或 readline 单独处理。

[Python 标准流](https://docs.python.org/3/library/sys.html#sys.stdin) · [bisect_left 语义](https://docs.python.org/3/library/bisect.html) · [MIT 6.006 算法讲义](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/pages/lecture-notes/)
