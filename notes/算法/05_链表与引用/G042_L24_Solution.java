/*
 * G042 | 24. 两两交换链表中的节点 | 中等 | 力扣 Hot 100 · LeetCode 24 · 官方分类「链表」
 * https://leetcode.cn/problems/swap-nodes-in-pairs/
 *
 * 给你一个链表，两两交换其中相邻的节点，并返回交换后链表的头节点。你必须在不修改节点内部的值的情况下完成本题（即，只能进行节点交换）。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/10/03/swap_ex1.jpg
 *
 * 输入：head = [1,2,3,4]
 * 输出：[2,1,4,3]
 *
 * 示例 2：
 *
 * 输入：head = []
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：head = [1]
 * 输出：[1]
 *
 * 提示：
 *
 * - 链表中节点的数目在范围 [0, 100] 内
 * - 0 <= Node.val <= 100
 */

public class G042_L24_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode swapPairs(ListNode head) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G042_L24_Solution obj = new G042_L24_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{1,2,3,4});
        System.out.println("swapPairs = " + obj.swapPairs(head));
    }
}
