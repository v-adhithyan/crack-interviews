from textwrap import dedent, indent


# Each entry is the body of the track's solve function.
BODIES = {
    "Two Sum": """
        seen = {}
        for index, value in enumerate(nums):
            complement = target - value
            if complement in seen:
                return [seen[complement], index]
            seen[value] = index
        return []
    """,
    "Merge Strings Alternately": """
        from itertools import zip_longest

        return "".join(a + b for a, b in zip_longest(word1, word2, fillvalue=""))
    """,
    "Move Zeroes": """
        write = 0
        for value in nums:
            if value != 0:
                nums[write] = value
                write += 1
        for index in range(write, len(nums)):
            nums[index] = 0
        return nums
    """,
    "Is Subsequence": """
        matched = 0
        for char in t:
            if matched < len(s) and s[matched] == char:
                matched += 1
        return matched == len(s)
    """,
    "Find Pivot Index": """
        left, right = 0, sum(nums)
        for index, value in enumerate(nums):
            right -= value
            if left == right:
                return index
            left += value
        return -1
    """,
    "Unique Number of Occurrences": """
        from collections import Counter

        counts = Counter(arr)
        return len(counts) == len(set(counts.values()))
    """,
    "Valid Parentheses": """
        opening = "([{"
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = []
        for char in s:
            if char in opening:
                stack.append(char)
            elif not stack or stack.pop() != pairs.get(char):
                return False
        return not stack
    """,
    "Counting Bits": """
        bits = [0] * (n + 1)
        for value in range(1, n + 1):
            bits[value] = bits[value >> 1] + (value & 1)
        return bits
    """,
    "Product of Array Except Self": """
        result = [1] * len(nums)
        prefix = 1
        for index, value in enumerate(nums):
            result[index] = prefix
            prefix *= value
        suffix = 1
        for index in range(len(nums) - 1, -1, -1):
            result[index] *= suffix
            suffix *= nums[index]
        return result
    """,
    "Longest Consecutive Sequence": """
        values = set(nums)
        best = 0
        for start in values:
            if start - 1 in values:
                continue
            end = start + 1
            while end in values:
                end += 1
            best = max(best, end - start)
        return best
    """,
    "String Compression": """
        from itertools import groupby

        compressed = []
        for char, group in groupby(chars):
            count = sum(1 for _ in group)
            compressed.append(char)
            if count > 1:
                compressed.append(str(count))
        return "".join(compressed)
    """,
    "Container With Most Water": """
        left, right = 0, len(height) - 1
        best = 0
        while left < right:
            best = max(best, (right - left) * min(height[left], height[right]))
            if height[left] <= height[right]:
                left += 1
            else:
                right -= 1
        return best
    """,
    "Max Number of K-Sum Pairs": """
        from collections import Counter

        unmatched = Counter()
        pairs = 0
        for value in nums:
            complement = k - value
            if unmatched[complement]:
                unmatched[complement] -= 1
                pairs += 1
            else:
                unmatched[value] += 1
        return pairs
    """,
    "Longest Substring Without Repeating Characters": """
        last_seen = {}
        left = best = 0
        for right, char in enumerate(s):
            left = max(left, last_seen.get(char, -1) + 1)
            last_seen[char] = right
            best = max(best, right - left + 1)
        return best
    """,
    "Max Consecutive Ones III": """
        left = zeroes = best = 0
        for right, value in enumerate(nums):
            zeroes += value == 0
            while zeroes > k:
                zeroes -= nums[left] == 0
                left += 1
            best = max(best, right - left + 1)
        return best
    """,
    "Longest Subarray of 1s After Deleting One": """
        left = zeroes = best = 0
        for right, value in enumerate(nums):
            zeroes += value == 0
            while zeroes > 1:
                zeroes -= nums[left] == 0
                left += 1
            best = max(best, right - left)
        return best
    """,
    "Determine if Two Strings Are Close": """
        from collections import Counter

        first, second = Counter(word1), Counter(word2)
        return first.keys() == second.keys() and sorted(first.values()) == sorted(second.values())
    """,
    "Decode String": """
        stack = []
        chunks = []
        count = 0
        for char in s:
            if "0" <= char <= "9":
                count = count * 10 + int(char)
            elif char == "[":
                stack.append((chunks, count))
                chunks, count = [], 0
            elif char == "]":
                prefix, repeat = stack.pop()
                prefix.append("".join(chunks) * repeat)
                chunks = prefix
            else:
                chunks.append(char)
        return "".join(chunks)
    """,
    "Asteroid Collision": """
        survivors = []
        for asteroid in asteroids:
            while survivors and survivors[-1] > 0 > asteroid:
                if survivors[-1] < -asteroid:
                    survivors.pop()
                else:
                    if survivors[-1] == -asteroid:
                        survivors.pop()
                    break
            else:
                survivors.append(asteroid)
        return survivors
    """,
    "Daily Temperatures": """
        waiting = []
        result = [0] * len(temperatures)
        for day, temperature in enumerate(temperatures):
            while waiting and temperatures[waiting[-1]] < temperature:
                previous = waiting.pop()
                result[previous] = day - previous
            waiting.append(day)
        return result
    """,
    "Koko Eating Bananas": """
        low, high = 1, max(piles)
        while low < high:
            speed = (low + high) // 2
            hours = sum((pile + speed - 1) // speed for pile in piles)
            if hours <= h:
                high = speed
            else:
                low = speed + 1
        return low
    """,
    "Search in Rotated Sorted Array": """
        low, high = 0, len(nums) - 1
        while low <= high:
            mid = (low + high) // 2
            if nums[mid] == target:
                return mid
            if nums[low] <= nums[mid]:
                if nums[low] <= target < nums[mid]:
                    high = mid - 1
                else:
                    low = mid + 1
            elif nums[mid] < target <= nums[high]:
                low = mid + 1
            else:
                high = mid - 1
        return -1
    """,
    "LRU Cache": """
        from collections import OrderedDict

        cache = OrderedDict()
        results = []
        for operation, args in zip(operations, values):
            key = args[0]
            if operation == "get":
                results.append(cache.get(key, -1))
                if key in cache:
                    cache.move_to_end(key)
            else:
                cache[key] = args[1]
                cache.move_to_end(key)
                if len(cache) > capacity:
                    cache.popitem(last=False)
        return results
    """,
    "Number of Provinces": """
        visited = set()
        provinces = 0
        for city in range(len(isConnected)):
            if city in visited:
                continue
            provinces += 1
            visited.add(city)
            pending = [city]
            while pending:
                for neighbor, connected in enumerate(isConnected[pending.pop()]):
                    if connected and neighbor not in visited:
                        visited.add(neighbor)
                        pending.append(neighbor)
        return provinces
    """,
    "Rotting Oranges": """
        from collections import deque

        pending = deque()
        fresh = 0
        for row, cells in enumerate(grid):
            for column, orange in enumerate(cells):
                if orange == 2:
                    pending.append((row, column, 0))
                elif orange == 1:
                    fresh += 1

        minutes = 0
        while pending and fresh:
            row, column, time = pending.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r, c = row + dr, column + dc
                if 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] == 1:
                    grid[r][c] = 2
                    fresh -= 1
                    minutes = time + 1
                    pending.append((r, c, minutes))
        return -1 if fresh else minutes
    """,
    "Course Schedule": """
        from collections import deque

        dependents = [[] for _ in range(numCourses)]
        remaining = [0] * numCourses
        for course, prerequisite in prerequisites:
            dependents[prerequisite].append(course)
            remaining[course] += 1
        ready = deque(course for course, count in enumerate(remaining) if count == 0)
        completed = 0
        while ready:
            completed += 1
            for course in dependents[ready.popleft()]:
                remaining[course] -= 1
                if remaining[course] == 0:
                    ready.append(course)
        return completed == numCourses
    """,
    "Kth Largest Element in an Array": """
        from heapq import heapify, heapreplace

        largest = nums[:k]
        heapify(largest)
        for index in range(k, len(nums)):
            if nums[index] > largest[0]:
                heapreplace(largest, nums[index])
        return largest[0]
    """,
    "House Robber": """
        previous, best = 0, 0
        for amount in nums:
            previous, best = best, max(best, previous + amount)
        return best
    """,
    "Unique Paths": """
        if not m or not n:
            return 0
        paths = [1] * n
        for _ in range(1, m):
            for column in range(1, n):
                paths[column] += paths[column - 1]
        return paths[-1]
    """,
    "Longest Common Subsequence": """
        previous = [0] * (len(text2) + 1)
        for first in text1:
            current = [0]
            for column, second in enumerate(text2, 1):
                if first == second:
                    current.append(previous[column - 1] + 1)
                else:
                    current.append(max(previous[column], current[-1]))
            previous = current
        return previous[-1]
    """,
    "Implement Trie": """
        root = {}
        end = object()
        results = []
        for operation, word in zip(operations, words):
            node = root
            if operation == "insert":
                for char in word:
                    node = node.setdefault(char, {})
                node[end] = True
                continue

            for char in word:
                node = node.get(char)
                if node is None:
                    break
            results.append(node is not None and (operation == "startsWith" or end in node))
        return results
    """,
    "Non-overlapping Intervals": """
        end = float("-inf")
        removed = 0
        for start, finish in sorted(intervals, key=lambda interval: interval[1]):
            if start < end:
                removed += 1
            else:
                end = finish
        return removed
    """,
    "Online Stock Span": """
        stack = []
        result = []
        for price in prices:
            span = 1
            while stack and stack[-1][0] <= price:
                span += stack.pop()[1]
            stack.append((price, span))
            result.append(span)
        return result
    """,
    "Trapping Rain Water": """
        left, right = 0, len(height) - 1
        left_max = right_max = water = 0
        while left < right:
            if height[left] <= height[right]:
                left_max = max(left_max, height[left])
                water += left_max - height[left]
                left += 1
            else:
                right_max = max(right_max, height[right])
                water += right_max - height[right]
                right -= 1
        return water
    """,
    "Minimum Window Substring": """
        from collections import Counter

        if not t:
            return ""
        needed = Counter(t)
        missing = len(t)
        left = best_start = 0
        best_length = len(s) + 1
        for right, char in enumerate(s):
            if needed[char] > 0:
                missing -= 1
            needed[char] -= 1
            while missing == 0:
                length = right - left + 1
                if length < best_length:
                    best_start, best_length = left, length
                outgoing = s[left]
                needed[outgoing] += 1
                if needed[outgoing] > 0:
                    missing += 1
                left += 1
        return s[best_start:best_start + best_length] if best_length <= len(s) else ""
    """,
    "Sliding Window Maximum": """
        from collections import deque

        candidates = deque()
        result = []
        for index, value in enumerate(nums):
            if candidates and candidates[0] <= index - k:
                candidates.popleft()
            while candidates and nums[candidates[-1]] <= value:
                candidates.pop()
            candidates.append(index)
            if index >= k - 1:
                result.append(nums[candidates[0]])
        return result
    """,
    "Largest Rectangle in Histogram": """
        stack = []
        best = 0
        for index, height in enumerate([*heights, 0]):
            start = index
            while stack and stack[-1][1] > height:
                start, previous = stack.pop()
                best = max(best, previous * (index - start))
            stack.append((start, height))
        return best
    """,
    "Edit Distance": """
        previous = list(range(len(word2) + 1))
        for row, first in enumerate(word1, 1):
            current = [row]
            for column, second in enumerate(word2, 1):
                if first == second:
                    current.append(previous[column - 1])
                else:
                    current.append(1 + min(previous[column - 1], previous[column], current[-1]))
            previous = current
        return previous[-1]
    """,
}


def build_reference(title, parameters):
    body = indent(dedent(BODIES[title]).strip("\n"), "    ")
    return f"def solve({parameters}):\n{body}\n"
