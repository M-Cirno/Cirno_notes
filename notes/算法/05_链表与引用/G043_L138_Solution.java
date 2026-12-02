/*
 * G043 | 138. 随机链表的复制 | 中等 | 力扣 Hot 100 · LeetCode 138 · 官方分类「链表」
 * https://leetcode.cn/problems/copy-list-with-random-pointer/
 *
 * 给你一个长度为 n 的链表，每个节点包含一个额外增加的随机指针 random ，该指针可以指向链表中的任何节点或空节点。
 *
 * 构造这个链表的 [深拷贝](https://baike.baidu.com/item/深拷贝/22785317?fr=aladdin)。 深拷贝应该正好由 n 个 全新 节点组成，其中每个新节点的值都设为其对应的原节点的值。新节点的 next 指针和 random 指针也都应指向复制链表中的新节点，并使原链表和复制链表中的这些指针能够表示相同的链表状态。复制链表中的指针都不应指向原链表中的节点 。
 *
 * 例如，如果原链表中有 X 和 Y 两个节点，其中 X.random --> Y 。那么在复制链表中对应的两个节点 x 和 y ，同样有 x.random --> y 。
 *
 * 返回复制链表的头节点。
 *
 * 用一个由 n 个节点组成的链表来表示输入/输出中的链表。每个节点用一个 [val, random_index] 表示：
 *
 * - val：一个表示 Node.val 的整数。
 * - random_index：随机指针指向的节点索引（范围从 0 到 n-1）；如果不指向任何节点，则为  null 。
 *
 * 你的代码 只 接受原链表的头节点 head 作为传入参数。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/01/09/e1.png
 *
 * 输入：head = [[7,null],[13,0],[11,4],[10,2],[1,0]]
 * 输出：[[7,null],[13,0],[11,4],[10,2],[1,0]]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/01/09/e2.png
 *
 * 输入：head = [[1,1],[2,1]]
 * 输出：[[1,1],[2,1]]
 *
 * 示例 3：
 *
 * 配图：https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/01/09/e3.png
 *
 * 输入：head = [[3,null],[3,0],[3,null]]
 * 输出：[[3,null],[3,0],[3,null]]
 *
 * 提示：
 *
 * - 0 <= n <= 1000
 * - -10^4 <= Node.val <= 10^4
 * - Node.random 为 null 或指向链表中的节点。
 */

public class G043_L138_Solution {

    public static class Node {
        int val;
        Node next;
        Node random;
        Node() {}
        Node(int val) { this.val = val; }
    }

    public Node copyRandomList(Node head) {
        return null;
    }

    private static Node buildRandomList(int[][] spec) {
        if (spec.length == 0) return null;
        Node[] nodes = new Node[spec.length];
        for (int i = 0; i < spec.length; i++) nodes[i] = new Node(spec[i][0]);
        for (int i = 0; i < spec.length; i++) {
            if (i + 1 < spec.length) nodes[i].next = nodes[i + 1];
            if (spec[i].length > 1 && spec[i][1] >= 0) nodes[i].random = nodes[spec[i][1]];
        }
        return nodes[0];
    }

    public static void main(String[] args) {
        G043_L138_Solution obj = new G043_L138_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        Node head = buildRandomList(new int[][]{{7,-1},{13,0},{11,4},{10,2},{1,0}});
        System.out.println("copyRandomList = " + obj.copyRandomList(head));
    }
}
