import pygame
import random

def create_objects(objects):
    for i in range (50):
            objects.append({
                "id" : i,
                "x" : random.randint(1,770),
                "y" : random.randint(1,570),
                "width" : 30,
                "height" : 30,
                "vx" : random.randint(-150, 150),
                "vy" : random.randint(-150, 150),
            })

def update_objects(objects, dt, screen_width, screen_height):
    for obj in objects:
        obj["x"] += obj["vx"] * dt
        obj["y"] += obj["vy"] * dt

        if (obj["x"] < 0):
                obj["x"] = 0
                obj["vx"] *= -1
        elif (obj["x"] + obj["width"] > screen_width):
            obj["x"] = screen_width - obj["width"]
            obj["vx"] *= -1

        if (obj["y"] < 0):
            obj["y"] = 0
            obj["vy"] *= -1
        elif (obj["y"] + obj["height"] > screen_height):
            obj["y"] = screen_height - obj["height"]
            obj["vy"] *= -1

def brute_force(objects, collision_set, collision_pairs):
    collision_set.clear()
    collision_pairs.clear()
    check_count = 0
    for i in range (len(objects)):
        for j in range(i + 1, len(objects)):
            obj1 = objects[i]
            obj2 = objects[j]
            is_colliding = check_aabb_collision(objects[i], objects[j])
            check_count += 1
            if (is_colliding == True):
                collision_set.add(obj1["id"])
                collision_set.add(obj2["id"])
                collision_pairs.add((obj1["id"], obj2["id"]))
    return check_count

def check_aabb_collision(A, B):
    if A["x"] + A["width"] >= B["x"] and A["x"] <= B["x"] + B["width"]:
        if A["y"] + A["height"] >= B["y"] and A["y"] <= B["y"] + B["height"]:
            return True
    return False

def render_objects(screen, objects, collision_set):
    for obj in objects:
        if obj["id"] in collision_set:
            pygame.draw.rect(screen, (255, 0, 0), (obj["x"], obj["y"], obj["width"], obj["height"]))
        else:
            pygame.draw.rect(screen, (0, 0, 255), (obj["x"], obj["y"], obj["width"], obj["height"]))

def main():
    ## 초기세팅
    pygame.init()

    objects = []
    collision_set = set()
    collision_pairs = set()
    
    ##random.seed(41)
    screen_width = 800
    screen_height = 600
    screen = pygame.display.set_mode((screen_width, screen_height))

    create_objects(objects)
    clock = pygame.time.Clock()

## 게임 루프
    is_loop = True

    while is_loop:
        for event in pygame.event.get():
           if event.type == pygame.QUIT:
               is_loop = False

        if is_loop:
            screen.fill((0, 0, 0))
            dt = clock.tick(60) / 1000.0
            update_objects(objects, dt, screen_width, screen_height)

            ## 충돌검사
            check_count = brute_force(objects, collision_set, collision_pairs)
            print(check_count)
            print(collision_pairs)

            ## 색상 결정
            render_objects(screen, objects, collision_set)
            
            pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()