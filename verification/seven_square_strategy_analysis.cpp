#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;

using U = uint64_t;
constexpr int W = 7, H = 7;
constexpr int HEIGHT_STATES = 1 << 21;
constexpr int CANDIDATES = 1 << 14;
constexpr U NONE = ~U(0);

struct Move {
    array<U, 3> after{NONE, NONE, NONE};
    int width = 0;
    int start = 0;
};
struct Played { U board; int remaining; };

int place[W];
vector<U> columns, lines, candidateBoards(CANDIDATES);
unordered_map<U, int> candidateIndex;
vector<uint8_t> noClearValues(HEIGHT_STATES);
vector<char> winningInvariant(CANDIDATES);

void initializeGeometry() {
    for (int x = 0; x < W; ++x) {
        place[x] = 1 << (3 * x);
        U mask = 0;
        for (int y = 0; y < H; ++y) mask |= U(1) << (W * y + x);
        columns.push_back(mask);
    }
    for (int y = 0; y < H; ++y)
        for (int x = 0; x <= W - 4; ++x)
            lines.push_back(U(15) << (W * y + x));
    for (int x = 0; x < W; ++x)
        for (int y = 0; y <= H - 4; ++y) {
            U mask = 0;
            for (int j = 0; j < 4; ++j) mask |= U(1) << (W * (y + j) + x);
            lines.push_back(mask);
        }
}
int topHeight(U board, int x) {
    U q = board & columns[x];
    return q ? (63 - __builtin_clzll(q)) / W + 1 : 0;
}
int heightVectorId(U board) {
    int id = 0;
    for (int x = 0; x < W; ++x) id += (H - topHeight(board, x)) * place[x];
    return id;
}
bool noClearLeftWins(U board, int turn) {
    return (noClearValues[heightVectorId(board)] >> turn) & 1;
}
bool containsClearLine(U board) {
    for (U line : lines) if ((board & line) == line) return true;
    return false;
}
U compactColumns(U board) {
    U result = 0;
    for (int x = 0; x < W; ++x) {
        int count = __builtin_popcountll(board & columns[x]);
        for (int y = 0; y < count; ++y) result |= U(1) << (W * y + x);
    }
    return result;
}
vector<Move> legalMoves(U board, int turn) {
    int tops[W];
    for (int x = 0; x < W; ++x) tops[x] = topHeight(board, x);
    vector<Move> result;
    for (int width = 1; width <= 3; ++width) {
        if ((turn == 0 && width == 3) || (turn == 1 && width == 1)) continue;
        const int blockHeight = 4 - width;
        for (int start = 0; start + width <= W; ++start) {
            int y = 0;
            for (int x = start; x < start + width; ++x) y = max(y, tops[x]);
            if (y + blockHeight > H) continue;
            U next = board;
            for (int dy = 0; dy < blockHeight; ++dy)
                for (int dx = 0; dx < width; ++dx)
                    next |= U(1) << (W * (y + dy) + start + dx);
            Move move;
            move.after[0] = next;
            move.width = width;
            move.start = start;
            for (int pass = 1; pass <= 2; ++pass) {
                U removed = 0;
                for (U line : lines) if ((next & line) == line) removed |= line;
                if (!removed) break;
                next = compactColumns(next & ~removed);
                move.after[pass] = next;
            }
            if (move.after[2] != NONE) assert(!containsClearLine(next));
            result.push_back(move);
        }
    }
    return result;
}
Played play(const Move& move, int remaining) {
    int clears = 0;
    while (clears < 2 && clears < remaining && move.after[clears + 1] != NONE) ++clears;
    return {move.after[clears], remaining - clears};
}
void computeNoClearValues() {
    for (int id = 0; id < HEIGHT_STATES; ++id) {
        int heights[W], z = id;
        for (int x = 0; x < W; ++x) { heights[x] = z & 7; z >>= 3; }
        bool leftWins = false, rightWins = true;
        for (int width = 1; width <= 3; ++width) {
            const int blockHeight = 4 - width;
            for (int start = 0; start + width <= W; ++start) {
                int minimum = 7;
                for (int x = start; x < start + width; ++x) minimum = min(minimum, heights[x]);
                int newHeight = minimum - blockHeight;
                if (newHeight < 0) continue;
                int nextId = id;
                for (int x = start; x < start + width; ++x)
                    nextId += (newHeight - heights[x]) * place[x];
                assert(nextId < id);
                if (width < 3 && (noClearValues[nextId] & 2)) leftWins = true;
                if (width > 1 && !(noClearValues[nextId] & 1)) rightWins = false;
            }
        }
        noClearValues[id] = uint8_t(leftWins) | (uint8_t(rightWins) << 1);
    }
    assert(noClearValues.back() == 3);
}
void buildCandidates() {
    for (int id = 0; id < CANDIDATES; ++id) {
        U board = 0;
        for (int x = 0; x < W; ++x) {
            int height = (id >> (2 * x)) & 3;
            for (int y = 0; y < height; ++y) board |= U(1) << (W * y + x);
        }
        candidateBoards[id] = board;
        candidateIndex[board] = id;
    }
}
void computeInvariant() {
    vector<vector<vector<int>>> requirements(CANDIDATES);
    for (int id = 0; id < CANDIDATES; ++id) {
        U board = candidateBoards[id];
        for (const Move& rightMove : legalMoves(board, 1)) {
            for (int budget = 1; budget <= 5; ++budget) {
                Played afterRight = play(rightMove, budget);
                if (afterRight.remaining == 0) {
                    if (!noClearLeftWins(afterRight.board, 0)) requirements[id].push_back({});
                    continue;
                }
                vector<int> responses;
                bool solvedWithoutInvariant = false;
                for (const Move& leftMove : legalMoves(afterRight.board, 0)) {
                    Played afterLeft = play(leftMove, afterRight.remaining);
                    if (afterLeft.remaining == 0) {
                        if (noClearLeftWins(afterLeft.board, 1)) {
                            solvedWithoutInvariant = true;
                            break;
                        }
                    } else {
                        auto it = candidateIndex.find(afterLeft.board);
                        if (it != candidateIndex.end()) responses.push_back(it->second);
                    }
                }
                if (!solvedWithoutInvariant) {
                    sort(responses.begin(), responses.end());
                    responses.erase(unique(responses.begin(), responses.end()), responses.end());
                    requirements[id].push_back(move(responses));
                }
            }
        }
    }
    int stableCount = 0;
    for (int id = 0; id < CANDIDATES; ++id) {
        winningInvariant[id] = !containsClearLine(candidateBoards[id]);
        stableCount += winningInvariant[id];
    }
    assert(stableCount == 7312);
    while (true) {
        int removed = 0;
        for (int id = 0; id < CANDIDATES; ++id) if (winningInvariant[id]) {
            for (const auto& options : requirements[id]) {
                bool hasGoodResponse = any_of(options.begin(), options.end(),
                    [&](int next) { return winningInvariant[next]; });
                if (!hasGoodResponse) {
                    winningInvariant[id] = false;
                    ++removed;
                    break;
                }
            }
        }
        if (!removed) break;
    }
    assert(count(winningInvariant.begin(), winningInvariant.end(), true) == 6477);
    assert(winningInvariant[0]);
}
vector<Move> winningResponses(U board, int remaining) {
    vector<Move> good;
    for (const Move& leftMove : legalMoves(board, 0)) {
        Played afterLeft = play(leftMove, remaining);
        bool wins;
        if (afterLeft.remaining == 0) wins = noClearLeftWins(afterLeft.board, 1);
        else {
            auto it = candidateIndex.find(afterLeft.board);
            wins = it != candidateIndex.end() && winningInvariant[it->second];
        }
        if (wins) good.push_back(leftMove);
    }
    return good;
}
void simulateReachablePolicy() {
    set<pair<int, int>> visited;
    queue<pair<int, int>> pending;
    map<int, int> byBudget;
    for (int r = 1; r <= 5; ++r) {
        visited.insert({0, r});
        pending.push({0, r});
    }
    long long rightCases = 0, autoWins = 0, inside = 0, outside = 0, square = 0;
    while (!pending.empty()) {
        auto [id, budget] = pending.front();
        pending.pop();
        ++byBudget[budget];
        U board = candidateBoards[id];
        for (const Move& rightMove : legalMoves(board, 1)) {
            ++rightCases;
            Played afterRight = play(rightMove, budget);
            if (afterRight.remaining == 0) {
                assert(noClearLeftWins(afterRight.board, 0));
                ++autoWins;
                continue;
            }
            vector<Move> good = winningResponses(afterRight.board, afterRight.remaining);
            assert(!good.empty());
            auto insideIt = find_if(good.begin(), good.end(), [&](const Move& m) {
                return m.width == 1 && m.start >= rightMove.start &&
                       m.start < rightMove.start + rightMove.width;
            });
            Move chosen;
            if (insideIt != good.end()) {
                chosen = *insideIt;
                ++inside;
            } else {
                auto verticalIt = find_if(good.begin(), good.end(), [](const Move& m) { return m.width == 1; });
                if (verticalIt != good.end()) {
                    chosen = *verticalIt;
                    ++outside;
                } else {
                    chosen = good.front();
                    assert(chosen.width == 2);
                    ++square;
                }
            }
            Played afterLeft = play(chosen, afterRight.remaining);
            if (afterLeft.remaining > 0) {
                auto it = candidateIndex.find(afterLeft.board);
                assert(it != candidateIndex.end() && winningInvariant[it->second]);
                if (budget < 5) {
                    if (visited.insert({it->second, afterLeft.remaining}).second)
                        pending.push({it->second, afterLeft.remaining});
                } else {
                    for (int r = afterLeft.remaining; r <= 5; ++r)
                        if (visited.insert({it->second, r}).second)
                            pending.push({it->second, r});
                }
            }
        }
    }
    cout << "reachable policy states: " << visited.size() << "\n";
    cout << "reachable states by budget class:";
    for (auto [r, n] : byBudget) cout << " r=" << r << ":" << n;
    cout << "\nreachable right-move cases: " << rightCases << "\n";
    cout << "right-move auto-wins: " << autoWins << "\n";
    cout << "chosen vertical inside opponent footprint: " << inside << "\n";
    cout << "chosen vertical outside opponent footprint: " << outside << "\n";
    cout << "chosen square fallback: " << square << "\n";
}
int main() {
    initializeGeometry();
    computeNoClearValues();
    buildCandidates();
    computeInvariant();

    long long rightCases = 0, autoWins = 0, responseCases = 0;
    long long withVertical = 0, withVerticalInside = 0, withClearResponse = 0;
    long long squareOnly = 0;
    map<int, long long> noVerticalByBudget;
    map<pair<int, int>, long long> priorityHistogram;

    for (int id = 0; id < CANDIDATES; ++id) if (winningInvariant[id]) {
        U board = candidateBoards[id];
        for (const Move& rightMove : legalMoves(board, 1)) {
            for (int budget = 1; budget <= 5; ++budget) {
                ++rightCases;
                Played afterRight = play(rightMove, budget);
                if (afterRight.remaining == 0) {
                    assert(noClearLeftWins(afterRight.board, 0));
                    ++autoWins;
                    continue;
                }
                ++responseCases;
                vector<Move> legal = legalMoves(afterRight.board, 0);
                vector<Move> good = winningResponses(afterRight.board, afterRight.remaining);
                assert(!good.empty());

                int legalVerticalMask = 0, goodVerticalMask = 0;
                bool hasClear = false, hasInsideVertical = false;
                for (const Move& move : legal) if (move.width == 1)
                    legalVerticalMask |= 1 << move.start;
                for (const Move& move : good) {
                    Played result = play(move, afterRight.remaining);
                    if (result.remaining < afterRight.remaining) hasClear = true;
                    if (move.width == 1) {
                        goodVerticalMask |= 1 << move.start;
                        if (move.start >= rightMove.start && move.start < rightMove.start + rightMove.width)
                            hasInsideVertical = true;
                    }
                }
                if (goodVerticalMask) {
                    ++withVertical;
                    priorityHistogram[{legalVerticalMask, goodVerticalMask}]++;
                } else {
                    ++squareOnly;
                    ++noVerticalByBudget[budget];
                }
                if (hasInsideVertical) ++withVerticalInside;
                if (hasClear) ++withClearResponse;
            }
        }
    }

    vector<int> order = {0, 1, 2, 3, 4, 5, 6}, bestOrder;
    long long bestPriority = -1;
    int perfectOrders = 0;
    do {
        long long score = 0;
        for (auto [masks, frequency] : priorityHistogram) {
            int firstLegal = -1;
            for (int x : order) if (masks.first & (1 << x)) { firstLegal = x; break; }
            if (firstLegal >= 0 && (masks.second & (1 << firstLegal))) score += frequency;
        }
        if (score > bestPriority) { bestPriority = score; bestOrder = order; }
        if (score == withVertical) ++perfectOrders;
    } while (next_permutation(order.begin(), order.end()));

    int openingMoves = 0;
    for (const Move& opening : legalMoves(0, 0)) {
        auto it = candidateIndex.find(opening.after[0]);
        assert(it != candidateIndex.end() && winningInvariant[it->second]);
        ++openingMoves;
    }
    assert(openingMoves == 13);

    cout << "stable compact candidates: 7312\n";
    cout << "winning invariant states: 6477\n";
    cout << "all 13 Left opening moves enter the invariant for positive budget\n";
    cout << "right-move/budget cases: " << rightCases << "\n";
    cout << "right-move auto-wins: " << autoWins << "\n";
    cout << "Left response cases: " << responseCases << "\n";
    cout << "cases with a winning vertical reply: " << withVertical << "\n";
    cout << "cases with a winning vertical reply inside Right's footprint: " << withVerticalInside << "\n";
    cout << "cases with a winning reply causing at least one clear: " << withClearResponse << "\n";
    cout << "cases where this invariant has no winning vertical reply: " << squareOnly << "\n";
    cout << "no winning vertical by remaining budget:";
    for (auto [budget, n] : noVerticalByBudget) cout << " r=" << budget << ":" << n;
    cout << "\n";
    cout << "best fixed priority order for first legal vertical: ";
    for (int x : bestOrder) cout << x;
    cout << " covers " << bestPriority << "/" << withVertical
         << " cases; perfect orders=" << perfectOrders << "\n";
    simulateReachablePolicy();
}
