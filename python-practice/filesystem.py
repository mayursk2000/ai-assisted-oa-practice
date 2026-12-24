from dataclasses import dataclass, field

@dataclass
class Node:
    name: str
    size: int | None = None
    children: list["Node"] = field(default_factory=list)

@dataclass
class StorageReport:
    directory_sizes: dict[str, int]
    over_quota: list[str]

def analyze_storage(root: Node, quota: int)-> StorageReport:

    if type(quota) is not int or quota<0 or root is None:
        raise ValueError

    directory_sizes: dict[str, int] = {}
    over_quota: list[str] = []

    def compute_sizes(root: Node)-> int :
            if root.size is not None:

                if root.children is None:
                    return root.size

                
            
    
            size = 0
    
            for children in root.children:
                size+=compute_sizes(children)
    
            size+=root.size
    
            directory_sizes[root] = size
    
            if directory_sizes[root] > quota:
                over_quota.append(root)
    
            return size
    
    final_size = compute_sizes(root)



    

    over_quota.sort()
    return StorageReport(directory_sizes= directory_sizes, over_quota=over_quota)
    