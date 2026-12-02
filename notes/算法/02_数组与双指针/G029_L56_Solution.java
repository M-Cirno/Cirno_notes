/*
 * G029 | 56. 合并区间 | 中等 | 力扣 Hot 100 · LeetCode 56 · 官方分类「普通数组」
 * https://leetcode.cn/problems/merge-intervals/
 *
 * 以数组 intervals 表示若干个区间的集合，其中单个区间为 intervals[i] = [start_i, end_i] 。请你合并所有重叠的区间，并返回 一个不重叠的区间数组，该数组需恰好覆盖输入中的所有区间 。
 *
 * 示例 1：
 *
 * 输入：intervals = [[1,3],[2,6],[8,10],[15,18]]
 * 输出：[[1,6],[8,10],[15,18]]
 * 解释：区间 [1,3] 和 [2,6] 重叠, 将它们合并为 [1,6].
 *
 * 示例 2：
 *
 * 输入：intervals = [[1,4],[4,5]]
 * 输出：[[1,5]]
 * 解释：区间 [1,4] 和 [4,5] 可被视为重叠区间。
 *
 * 示例 3：
 *
 * 输入：intervals = [[4,7],[1,4]]
 * 输出：[[1,7]]
 * 解释：区间 [1,4] 和 [4,7] 可被视为重叠区间。
 *
 * 提示：
 *
 * - 1 <= intervals.length <= 10^4
 * - intervals[i].length == 2
 * - 0 <= start_i <= end_i <= 10^4
 */

public class G029_L56_Solution {

    public int[][] merge(int[][] intervals) {
        return null;
    }

    public static void main(String[] args) {
        G029_L56_Solution obj = new G029_L56_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[][] intervals = new int[][]{{1,3},{2,6},{8,10},{15,18}};
        System.out.println("merge = " + obj.merge(intervals));
    }
}
