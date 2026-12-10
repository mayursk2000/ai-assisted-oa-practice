import java.util.*;

public class SocialNetwork {

    public HashMap<String, List<String>> graph = new HashMap<>();
    
    public void addUser(String user){
        if(!graph.keySet().contains(user)){
            graph.put(user, new ArrayList<>());
        }
    }

    public void addFriendship(String userA, String userB){
        if(userA.equals(userB)){
            throw new IllegalArgumentException("No self friendships!");
        }

        if(userA.equals("") || userB.equals("")){
            throw new IllegalArgumentException("Illegal args!");
        }

        addUser(userA);
        addUser(userB);

        if(!graph.get(userA).contains(userB)){
            graph.get(userA).add(userB);
        }

        if(!graph.get(userB).contains(userA)){
            graph.get(userB).add(userA);
        }

    }


    public void removeFriendship(String userA, String userB){
       if(userA.equals(userB)){
            throw new IllegalArgumentException("No self friendships!");
        }
        
        if(userA.equals("") || userB.equals("")){
            throw new IllegalArgumentException("Illegal args!");
        }


        if (graph.containsKey(userA)) {
            graph.get(userA).remove(userB);
        }

        if (graph.containsKey(userB)) {
            graph.get(userB).remove(userA);
        }


    }

    public List<String> shortestConnection(String start, String target, int k){
        
        Queue<String> queue = new ArrayDeque<>();
        Map<String, String> parent = new HashMap<>();

        //track the visited users
        queue.add(start);
        parent.put(start, null);

        int hops = 0;

        while(!queue.isEmpty() && hops <= k){
            int size = queue.size();

            for(int i = 0; i < size; i++){
                String current = queue.remove();

                if(current.equals(target)){
                    return buildPath(parent, target);
                }

                if(hops == k){
                    continue;
                }

                for(String friend: graph.get(current)) {
                    if(!parent.containsKey(friend)){
                        parent.put(friend, current);
                        queue.add(friend);
                    }
                }
            }

            hops++;
        }

        return new ArrayList<>();

    }

    private List<String> buildPath(
        Map<String, String> parent, String target
    ) {
        List<String> path = new ArrayList<>();

        for(String current = target; current != null; current = parent.get(current)){
            path.add(current);
        }

        Collections.reverse(path);
        return path;
    }

    public List<String> recommendFriends(String user, int limit) {

    Set<String> directFriends = new HashSet<>(graph.get(user));
    Map<String, Integer> mutualCount = new HashMap<>();

    for (String friend : directFriends) {
        for (String candidate : graph.get(friend)) {

            // Exclude yourself and existing friends.
            if (candidate.equals(user) ||
                    directFriends.contains(candidate)) {
                continue;
            }

            mutualCount.put(
                candidate,
                mutualCount.getOrDefault(candidate, 0) + 1
            );
        }
    }

    List<String> result = new ArrayList<>(mutualCount.keySet());

    result.sort((a, b) -> {
        int comparison =
            Integer.compare(mutualCount.get(b), mutualCount.get(a));

        return comparison != 0 ? comparison : a.compareTo(b);
    });

    return new ArrayList<>(
        result.subList(0, Math.min(limit, result.size()))
    );
}





    

}
