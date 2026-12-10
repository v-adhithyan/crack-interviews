from textwrap import dedent, indent


# Each entry is the body of the track's solve method.
BODIES = {
    "Two Sum": """
        Map<Integer, Integer> seen = new HashMap<>();
        for (int index = 0; index < nums.length; index++) {
            long complement = (long) target - nums[index];
            if (complement >= Integer.MIN_VALUE && complement <= Integer.MAX_VALUE
                    && seen.containsKey((int) complement)) {
                return new int[]{seen.get((int) complement), index};
            }
            seen.put(nums[index], index);
        }
        return new int[0];
    """,
    "Merge Strings Alternately": """
        StringBuilder merged = new StringBuilder();
        for (int index = 0; index < Math.max(word1.length(), word2.length()); index++) {
            if (index < word1.length()) merged.append(word1.charAt(index));
            if (index < word2.length()) merged.append(word2.charAt(index));
        }
        return merged.toString();
    """,
    "Move Zeroes": """
        int write = 0;
        for (int value : nums) {
            if (value != 0) nums[write++] = value;
        }
        Arrays.fill(nums, write, nums.length, 0);
        return nums;
    """,
    "Is Subsequence": """
        int matched = 0;
        for (int index = 0; index < t.length() && matched < s.length(); index++) {
            if (s.charAt(matched) == t.charAt(index)) matched++;
        }
        return matched == s.length();
    """,
    "Find Pivot Index": """
        long left = 0;
        long right = 0;
        for (int value : nums) right += value;
        for (int index = 0; index < nums.length; index++) {
            right -= nums[index];
            if (left == right) return index;
            left += nums[index];
        }
        return -1;
    """,
    "Unique Number of Occurrences": """
        Map<Integer, Integer> counts = new HashMap<>();
        for (int value : arr) counts.merge(value, 1, Integer::sum);
        return counts.size() == new HashSet<>(counts.values()).size();
    """,
    "Valid Parentheses": """
        Map<Character, Character> pairs = Map.of(')', '(', ']', '[', '}', '{');
        Deque<Character> stack = new ArrayDeque<>();
        for (char bracket : s.toCharArray()) {
            if (bracket == '(' || bracket == '[' || bracket == '{') {
                stack.push(bracket);
            } else if (stack.isEmpty() || !stack.pop().equals(pairs.get(bracket))) {
                return false;
            }
        }
        return stack.isEmpty();
    """,
    "Counting Bits": """
        int[] bits = new int[n + 1];
        for (int value = 1; value <= n; value++) {
            bits[value] = bits[value >> 1] + (value & 1);
        }
        return bits;
    """,
    "Product of Array Except Self": """
        int[] result = new int[nums.length];
        int prefix = 1;
        for (int index = 0; index < nums.length; index++) {
            result[index] = prefix;
            prefix *= nums[index];
        }
        int suffix = 1;
        for (int index = nums.length - 1; index >= 0; index--) {
            result[index] *= suffix;
            suffix *= nums[index];
        }
        return result;
    """,
    "Longest Consecutive Sequence": """
        Set<Long> values = new HashSet<>();
        for (int value : nums) values.add((long) value);
        int best = 0;
        for (long start : values) {
            if (values.contains(start - 1)) continue;
            long end = start + 1;
            while (values.contains(end)) end++;
            best = Math.max(best, (int) (end - start));
        }
        return best;
    """,
    "String Compression": """
        StringBuilder compressed = new StringBuilder();
        int start = 0;
        while (start < chars.length()) {
            char current = chars.charAt(start);
            int end = start + 1;
            while (end < chars.length() && chars.charAt(end) == current) end++;
            compressed.append(current);
            if (end - start > 1) compressed.append(end - start);
            start = end;
        }
        return compressed.toString();
    """,
    "Container With Most Water": """
        int left = 0;
        int right = height.length - 1;
        long best = 0;
        while (left < right) {
            long area = (long) (right - left) * Math.min(height[left], height[right]);
            best = Math.max(best, area);
            if (height[left] <= height[right]) {
                left++;
            } else {
                right--;
            }
        }
        return best;
    """,
    "Max Number of K-Sum Pairs": """
        Map<Long, Integer> unmatched = new HashMap<>();
        int pairs = 0;
        for (long value : nums) {
            long complement = k - value;
            int count = unmatched.getOrDefault(complement, 0);
            if (count > 0) {
                unmatched.put(complement, count - 1);
                pairs++;
            } else {
                unmatched.merge(value, 1, Integer::sum);
            }
        }
        return pairs;
    """,
    "Longest Substring Without Repeating Characters": """
        Map<Character, Integer> lastSeen = new HashMap<>();
        int left = 0;
        int best = 0;
        for (int right = 0; right < s.length(); right++) {
            char current = s.charAt(right);
            left = Math.max(left, lastSeen.getOrDefault(current, -1) + 1);
            lastSeen.put(current, right);
            best = Math.max(best, right - left + 1);
        }
        return best;
    """,
    "Max Consecutive Ones III": """
        int left = 0;
        int zeroes = 0;
        int best = 0;
        for (int right = 0; right < nums.length; right++) {
            if (nums[right] == 0) zeroes++;
            while (zeroes > k) {
                if (nums[left++] == 0) zeroes--;
            }
            best = Math.max(best, right - left + 1);
        }
        return best;
    """,
    "Longest Subarray of 1s After Deleting One": """
        int left = 0;
        int zeroes = 0;
        int best = 0;
        for (int right = 0; right < nums.length; right++) {
            if (nums[right] == 0) zeroes++;
            while (zeroes > 1) {
                if (nums[left++] == 0) zeroes--;
            }
            best = Math.max(best, right - left);
        }
        return best;
    """,
    "Determine if Two Strings Are Close": """
        Map<Character, Integer> first = new HashMap<>();
        Map<Character, Integer> second = new HashMap<>();
        for (char letter : word1.toCharArray()) first.merge(letter, 1, Integer::sum);
        for (char letter : word2.toCharArray()) second.merge(letter, 1, Integer::sum);
        if (!first.keySet().equals(second.keySet())) return false;
        List<Integer> firstCounts = new ArrayList<>(first.values());
        List<Integer> secondCounts = new ArrayList<>(second.values());
        Collections.sort(firstCounts);
        Collections.sort(secondCounts);
        return firstCounts.equals(secondCounts);
    """,
    "Decode String": """
        Deque<StringBuilder> prefixes = new ArrayDeque<>();
        Deque<Integer> repeats = new ArrayDeque<>();
        StringBuilder current = new StringBuilder();
        int count = 0;
        for (char character : s.toCharArray()) {
            if (character >= '0' && character <= '9') {
                count = count * 10 + (character - '0');
            } else if (character == '[') {
                prefixes.push(current);
                repeats.push(count);
                current = new StringBuilder();
                count = 0;
            } else if (character == ']') {
                current = prefixes.pop().append(current.toString().repeat(repeats.pop()));
            } else {
                current.append(character);
            }
        }
        return current.toString();
    """,
    "Asteroid Collision": """
        Deque<Integer> survivors = new ArrayDeque<>();
        for (int asteroid : asteroids) {
            boolean alive = true;
            while (!survivors.isEmpty() && survivors.peekLast() > 0 && asteroid < 0) {
                long incoming = -(long) asteroid;
                int previous = survivors.peekLast();
                if (previous < incoming) {
                    survivors.removeLast();
                } else {
                    if (previous == incoming) survivors.removeLast();
                    alive = false;
                    break;
                }
            }
            if (alive) survivors.addLast(asteroid);
        }
        return new ArrayList<>(survivors);
    """,
    "Daily Temperatures": """
        Deque<Integer> waiting = new ArrayDeque<>();
        int[] result = new int[temperatures.length];
        for (int day = 0; day < temperatures.length; day++) {
            while (!waiting.isEmpty() && temperatures[waiting.peek()] < temperatures[day]) {
                int previous = waiting.pop();
                result[previous] = day - previous;
            }
            waiting.push(day);
        }
        return result;
    """,
    "Koko Eating Bananas": """
        int low = 1;
        int high = Arrays.stream(piles).max().orElseThrow();
        while (low < high) {
            int speed = low + (high - low) / 2;
            long hours = 0;
            for (int pile : piles) hours += (pile + (long) speed - 1) / speed;
            if (hours <= h) {
                high = speed;
            } else {
                low = speed + 1;
            }
        }
        return low;
    """,
    "Search in Rotated Sorted Array": """
        int low = 0;
        int high = nums.length - 1;
        while (low <= high) {
            int mid = low + (high - low) / 2;
            if (nums[mid] == target) return mid;
            if (nums[low] <= nums[mid]) {
                if (nums[low] <= target && target < nums[mid]) {
                    high = mid - 1;
                } else {
                    low = mid + 1;
                }
            } else if (nums[mid] < target && target <= nums[high]) {
                low = mid + 1;
            } else {
                high = mid - 1;
            }
        }
        return -1;
    """,
    "LRU Cache": """
        Map<Integer, Integer> cache = new LinkedHashMap<>(16, 0.75f, true);
        List<Integer> results = new ArrayList<>();
        for (int index = 0; index < operations.length; index++) {
            int key = values[index][0];
            if (operations[index].equals("get")) {
                results.add(cache.getOrDefault(key, -1));
            } else {
                cache.put(key, values[index][1]);
                if (cache.size() > capacity) cache.remove(cache.keySet().iterator().next());
            }
        }
        return results;
    """,
    "Number of Provinces": """
        boolean[] visited = new boolean[isConnected.length];
        Deque<Integer> pending = new ArrayDeque<>();
        int provinces = 0;
        for (int city = 0; city < visited.length; city++) {
            if (visited[city]) continue;
            provinces++;
            visited[city] = true;
            pending.push(city);
            while (!pending.isEmpty()) {
                int[] neighbors = isConnected[pending.pop()];
                for (int neighbor = 0; neighbor < visited.length; neighbor++) {
                    if (neighbors[neighbor] == 1 && !visited[neighbor]) {
                        visited[neighbor] = true;
                        pending.push(neighbor);
                    }
                }
            }
        }
        return provinces;
    """,
    "Rotting Oranges": """
        Deque<int[]> pending = new ArrayDeque<>();
        int fresh = 0;
        for (int row = 0; row < grid.length; row++) {
            for (int column = 0; column < grid[row].length; column++) {
                if (grid[row][column] == 2) {
                    pending.add(new int[]{row, column, 0});
                } else if (grid[row][column] == 1) {
                    fresh++;
                }
            }
        }

        int minutes = 0;
        int[][] directions = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!pending.isEmpty() && fresh > 0) {
            int[] orange = pending.remove();
            for (int[] direction : directions) {
                int row = orange[0] + direction[0];
                int column = orange[1] + direction[1];
                if (row >= 0 && row < grid.length && column >= 0 && column < grid[row].length
                        && grid[row][column] == 1) {
                    grid[row][column] = 2;
                    fresh--;
                    minutes = orange[2] + 1;
                    pending.add(new int[]{row, column, minutes});
                }
            }
        }
        return fresh == 0 ? minutes : -1;
    """,
    "Course Schedule": """
        List<List<Integer>> dependents = new ArrayList<>();
        int[] remaining = new int[numCourses];
        for (int course = 0; course < numCourses; course++) dependents.add(new ArrayList<>());
        for (int[] pair : prerequisites) {
            dependents.get(pair[1]).add(pair[0]);
            remaining[pair[0]]++;
        }
        Deque<Integer> ready = new ArrayDeque<>();
        for (int course = 0; course < numCourses; course++) {
            if (remaining[course] == 0) ready.add(course);
        }
        int completed = 0;
        while (!ready.isEmpty()) {
            completed++;
            for (int course : dependents.get(ready.remove())) {
                if (--remaining[course] == 0) ready.add(course);
            }
        }
        return completed == numCourses;
    """,
    "Kth Largest Element in an Array": """
        PriorityQueue<Integer> largest = new PriorityQueue<>();
        for (int value : nums) {
            if (largest.size() < k) {
                largest.add(value);
            } else if (value > largest.peek()) {
                largest.remove();
                largest.add(value);
            }
        }
        return largest.element();
    """,
    "House Robber": """
        long previous = 0;
        long best = 0;
        for (int amount : nums) {
            long current = Math.max(best, previous + amount);
            previous = best;
            best = current;
        }
        return best;
    """,
    "Unique Paths": """
        if (m == 0 || n == 0) return 0;
        int[] paths = new int[n];
        Arrays.fill(paths, 1);
        for (int row = 1; row < m; row++) {
            for (int column = 1; column < n; column++) {
                paths[column] += paths[column - 1];
            }
        }
        return paths[n - 1];
    """,
    "Longest Common Subsequence": """
        int[] previous = new int[text2.length() + 1];
        for (int row = 0; row < text1.length(); row++) {
            int[] current = new int[previous.length];
            for (int column = 1; column < current.length; column++) {
                if (text1.charAt(row) == text2.charAt(column - 1)) {
                    current[column] = previous[column - 1] + 1;
                } else {
                    current[column] = Math.max(previous[column], current[column - 1]);
                }
            }
            previous = current;
        }
        return previous[text2.length()];
    """,
    "Implement Trie": """
        class Node {
            final Map<Character, Node> children = new HashMap<>();
            boolean terminal;
        }

        Node root = new Node();
        List<Boolean> results = new ArrayList<>();
        for (int index = 0; index < operations.length; index++) {
            Node node = root;
            String operation = operations[index];
            boolean insert = operation.equals("insert");
            for (int offset = 0; offset < words[index].length(); offset++) {
                char letter = words[index].charAt(offset);
                if (insert) {
                    node = node.children.computeIfAbsent(letter, unused -> new Node());
                } else {
                    node = node.children.get(letter);
                    if (node == null) break;
                }
            }
            if (insert) {
                node.terminal = true;
            } else {
                results.add(node != null && (operation.equals("startsWith") || node.terminal));
            }
        }
        return results;
    """,
    "Non-overlapping Intervals": """
        Arrays.sort(intervals, Comparator.comparingInt(interval -> interval[1]));
        int end = Integer.MIN_VALUE;
        int removed = 0;
        for (int[] interval : intervals) {
            if (interval[0] < end) {
                removed++;
            } else {
                end = interval[1];
            }
        }
        return removed;
    """,
    "Online Stock Span": """
        Deque<int[]> stack = new ArrayDeque<>();
        int[] result = new int[prices.length];
        for (int day = 0; day < prices.length; day++) {
            int price = prices[day];
            int span = 1;
            while (!stack.isEmpty() && stack.peek()[0] <= price) {
                span += stack.pop()[1];
            }
            stack.push(new int[]{price, span});
            result[day] = span;
        }
        return result;
    """,
    "Trapping Rain Water": """
        int left = 0;
        int right = height.length - 1;
        int leftMax = 0;
        int rightMax = 0;
        long water = 0;
        while (left < right) {
            if (height[left] <= height[right]) {
                leftMax = Math.max(leftMax, height[left]);
                water += leftMax - height[left++];
            } else {
                rightMax = Math.max(rightMax, height[right]);
                water += rightMax - height[right--];
            }
        }
        return water;
    """,
    "Minimum Window Substring": """
        if (t.isEmpty()) return "";
        Map<Character, Integer> needed = new HashMap<>();
        for (char letter : t.toCharArray()) needed.merge(letter, 1, Integer::sum);
        int missing = t.length();
        int left = 0;
        int bestStart = 0;
        int bestLength = s.length() + 1;
        for (int right = 0; right < s.length(); right++) {
            char incoming = s.charAt(right);
            if (needed.getOrDefault(incoming, 0) > 0) missing--;
            needed.merge(incoming, -1, Integer::sum);
            while (missing == 0) {
                int length = right - left + 1;
                if (length < bestLength) {
                    bestStart = left;
                    bestLength = length;
                }
                char outgoing = s.charAt(left++);
                if (needed.merge(outgoing, 1, Integer::sum) > 0) missing++;
            }
        }
        return bestLength <= s.length() ? s.substring(bestStart, bestStart + bestLength) : "";
    """,
    "Sliding Window Maximum": """
        if (nums.length == 0) return new int[0];
        Deque<Integer> candidates = new ArrayDeque<>();
        int[] result = new int[nums.length - k + 1];
        for (int index = 0; index < nums.length; index++) {
            if (!candidates.isEmpty() && candidates.peekFirst() <= index - k) {
                candidates.removeFirst();
            }
            while (!candidates.isEmpty() && nums[candidates.peekLast()] <= nums[index]) {
                candidates.removeLast();
            }
            candidates.addLast(index);
            if (index >= k - 1) result[index - k + 1] = nums[candidates.peekFirst()];
        }
        return result;
    """,
    "Largest Rectangle in Histogram": """
        Deque<Integer> stack = new ArrayDeque<>();
        long best = 0;
        for (int index = 0; index <= heights.length; index++) {
            int height = index == heights.length ? 0 : heights[index];
            while (!stack.isEmpty() && heights[stack.peek()] > height) {
                int previous = heights[stack.pop()];
                int left = stack.isEmpty() ? 0 : stack.peek() + 1;
                best = Math.max(best, (long) previous * (index - left));
            }
            stack.push(index);
        }
        return best;
    """,
    "Edit Distance": """
        int[] previous = new int[word2.length() + 1];
        for (int column = 0; column < previous.length; column++) previous[column] = column;
        for (int row = 1; row <= word1.length(); row++) {
            int[] current = new int[previous.length];
            current[0] = row;
            for (int column = 1; column < current.length; column++) {
                if (word1.charAt(row - 1) == word2.charAt(column - 1)) {
                    current[column] = previous[column - 1];
                } else {
                    current[column] = 1 + Math.min(previous[column - 1],
                        Math.min(previous[column], current[column - 1]));
                }
            }
            previous = current;
        }
        return previous[word2.length()];
    """,
}


def build_reference(title, parameters):
    body = indent(dedent(BODIES[title]).strip("\n"), " " * 8)
    return (
        "import java.util.*;\n\n"
        "class Solution {\n"
        f"    public Object solve({parameters}) {{\n"
        f"{body}\n"
        "    }\n"
        "}\n"
    )
