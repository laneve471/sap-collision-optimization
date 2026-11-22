def check_aabb_collision(A, B):
    if A["x"] + A["width"] >= B["x"] and A["x"] <= B["x"] + B["width"]:
        if A["y"] + A["height"] >= B["y"] and A["y"] <= B["y"] + B["height"]:
            return True
    return False

def main():
    objects = []
    objects.append({
        "name" : "A",
        "x" : 10,
        "y" : 20,
        "width" : 30,
        "height" : 40
    })
    objects.append({
        "name" : "B",
        "x" : 25,
        "y" : 35,
        "width" : 20,
        "height" : 20
    })
    objects.append({
        "name" : "C",
        "x" : 100,
        "y" : 100,
        "width" : 30,
        "height" : 30
    })

    for i in range (len(objects)):
        for j in range(i + 1, len(objects)):
            obj1 = objects[i]
            obj2 = objects[j]
            is_colliding = check_aabb_collision(objects[i], objects[j])
            print(f"{obj1["name"]} - {obj2["name"]} : {is_colliding}")

if __name__ == "__main__":
    main()
    
