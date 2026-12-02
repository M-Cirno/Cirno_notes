/*
 * G103 | 23. 合并 K 个升序链表 | 困难 | 力扣 Hot 100 · LeetCode 23 · 官方分类「链表」
 * https://leetcode.cn/problems/merge-k-sorted-lists/
 *
 * 给你一个链表数组，每个链表都已经按升序排列。
 *
 * 请你将所有链表合并到一个升序链表中，返回合并后的链表。
 *
 * 示例 1：
 *
 * 输入：lists = [[1,4,5],[1,3,4],[2,6]]
 * 输出：[1,1,2,3,4,4,5,6]
 * 解释：链表数组如下：
 * [
 *   1->4->5,
 *   1->3->4,
 *   2->6
 * ]
 * 将它们合并到一个有序链表中得到。
 * 1->1->2->3->4->4->5->6
 *
 * 示例 2：
 *
 * 输入：lists = []
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：lists = [[]]
 * 输出：[]
 *
 * 提示：
 *
 * - k == lists.length
 * - 0 <= k <= 10^4
 * - 0 <= lists[i].length <= 500
 * - -10^4 <= lists[i][j] <= 10^4
 * - lists[i] 按 升序 排列
 * - lists[i].length 的总和不超过 10^4
 */

public class G103_L23_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode mergeKLists(ListNode[] lists) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G103_L23_Solution obj = new G103_L23_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode[] lists = new ListNode[]{buildList(new int[]{1,4,5}),buildList(new int[]{1,3,4}),buildList(new int[]{2,6})};
        System.out.println("mergeKLists = " + obj.mergeKLists(lists));
    }
}
