/*
 * G046 | 148. 排序链表 | 中等 | 力扣 Hot 100 · LeetCode 148 · 官方分类「链表」
 * https://leetcode.cn/problems/sort-list/
 *
 * 给你链表的头结点 head ，请将其按 升序 排列并返回 排序后的链表 。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/09/14/sort_list_1.jpg
 *
 * 输入：head = [4,2,1,3]
 * 输出：[1,2,3,4]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/09/14/sort_list_2.jpg
 *
 * 输入：head = [-1,5,3,4,0]
 * 输出：[-1,0,3,4,5]
 *
 * 示例 3：
 *
 * 输入：head = []
 * 输出：[]
 *
 * 提示：
 *
 * - 链表中节点的数目在范围 [0, 5 * 10^4] 内
 * - -10^5 <= Node.val <= 10^5
 *
 * 进阶：你可以在 O(n log n) 时间复杂度和常数级空间复杂度下，对链表进行排序吗？
 */

public class G046_L148_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode sortList(ListNode head) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G046_L148_Solution obj = new G046_L148_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{4,2,1,3});
        System.out.println("sortList = " + obj.sortList(head));
    }
}
