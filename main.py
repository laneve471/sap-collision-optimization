import pygame
import random

def check_aabb_collision(A, B):
    if A["x"] + A["width"] >= B["x"] and A["x"] <= B["x"] + B["width"]:
        if A["y"] + A["height"] >= B["y"] and A["y"] <= B["y"] + B["height"]:
            return True
    return False

def main():
    
    pygame.init()

    objects = []
    
    ##random.seed(41)
    screen_width = 800
    screen_height = 600
    screen = pygame.display.set_mode((screen_width, screen_height))

    for i in range (10):
        objects.append({
            "id" : i,
            "x" : random.randint(1,770),
            "y" : random.randint(1,570),
            "width" : 30,
            "height" : 30
        })

        obj = objects[i]
        pygame.draw.rect(screen, (255, 0, 0), (obj["x"], obj["y"], obj["width"], obj["height"]))
        

    for i in range (len(objects)):
        for j in range(i + 1, len(objects)):
            obj1 = objects[i]
            obj2 = objects[j]
            is_colliding = check_aabb_collision(objects[i], objects[j])
            print(f"{obj1['id']} - {obj2['id']} : {is_colliding}")

    is_loop = True

    while is_loop:
        for event in pygame.event.get():
           if event.type == pygame.QUIT:
               is_loop = False

        if is_loop:
            pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
