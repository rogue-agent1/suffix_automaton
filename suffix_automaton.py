#!/usr/bin/env python3
"""Suffix automaton — O(n) construction for substring matching.

One file. Zero deps. Does one thing well.

The suffix automaton (DAWG) is the smallest DFA that recognizes all suffixes
of a string. O(n) states, O(n) construction. Supports:
- Substring search in O(|pattern|)
- Count distinct substrings in O(n)
- Longest common substring
"""
import sys

class State:
    __slots__ = ('len', 'link', 'trans', 'cnt')
    def __init__(self, length=0, link=-1):
        self.len = length
        self.link = link
        self.trans = {}
        self.cnt = 0

class SuffixAutomaton:
    def __init__(self, s=""):
        self.states = [State(0, -1)]
        self.last = 0
        for c in s:
            self.extend(c)

    def extend(self, c):
        cur = len(self.states)
        self.states.append(State(self.states[self.last].len + 1))
        self.states[cur].cnt = 1
        p = self.last
        while p != -1 and c not in self.states[p].trans:
            self.states[p].trans[c] = cur
            p = self.states[p].link
        if p == -1:
            self.states[cur].link = 0
        else:
            q = self.states[p].trans[c]
            if self.states[p].len + 1 == self.states[q].len:
                self.states[cur].link = q
            else:
                clone = len(self.states)
                self.states.append(State(self.states[p].len + 1, self.states[q].link))
                self.states[clone].trans = dict(self.states[q].trans)
                while p != -1 and self.states[p].trans.get(c) == q:
                    self.states[p].trans[c] = clone
                    p = self.states[p].link
                self.states[q].link = clone
                self.states[cur].link = clone
        self.last = cur

    def contains(self, pattern):
        cur = 0
        for c in pattern:
            if c not in self.states[cur].trans:
                return False
            cur = self.states[cur].trans[c]
        return True

    def count_distinct_substrings(self):
        return sum(s.len - self.states[s.link].len for s in self.states[1:])

    def count_occurrences(self, pattern):
        """Count occurrences after propagating endpos sizes."""
        # Topological sort by length
        order = sorted(range(len(self.states)), key=lambda i: -self.states[i].len)
        for v in order:
            if self.states[v].link >= 0:
                self.states[self.states[v].link].cnt += self.states[v].cnt
        cur = 0
        for c in pattern:
            if c not in self.states[cur].trans:
                return 0
            cur = self.states[cur].trans[c]
        return self.states[cur].cnt

def longest_common_substring(s1, s2):
    sa = SuffixAutomaton(s1)
    cur, length, best, best_pos = 0, 0, 0, 0
    for i, c in enumerate(s2):
        while cur != 0 and c not in sa.states[cur].trans:
            cur = sa.states[cur].link
            length = sa.states[cur].len
        if c in sa.states[cur].trans:
            cur = sa.states[cur].trans[c]
            length += 1
        if length > best:
            best = length
            best_pos = i
    return s2[best_pos - best + 1:best_pos + 1] if best else ""

def main():
    text = "abcabcabc"
    sa = SuffixAutomaton(text)
    print(f"Text: '{text}'")
    print(f"States: {len(sa.states)}")
    print(f"Distinct substrings: {sa.count_distinct_substrings()}")
    for pat in ["abc", "cab", "xyz", "bcab"]:
        print(f"  contains('{pat}'): {sa.contains(pat)}")
    s1, s2 = "abcdefgh", "xyzabcdwww"
    lcs = longest_common_substring(s1, s2)
    print(f"\nLCS('{s1}', '{s2}') = '{lcs}'")

if __name__ == "__main__":
    main()
