import os
import random
import math
import pygame
from pygame import mixer
from os import listdir
from os.path import isfile, join

pygame.init()

pygame.display.set_caption("Platformer King ")
icon = pygame.image.load(join("assets", "icon.png"))
pygame.display.set_icon(icon)

mixer.music.load(join('assets','Music','background.mp3'))
mixer.music.play(-1)

WIDTH, HEIGHT = 1200, 800
FPS = 60
PLAYER_VEL = 5

window = pygame.display.set_mode((WIDTH, HEIGHT))

def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]


def load_sprite_sheets(dir1, dir2, width, height, direction=False):
    path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path, f))]
    all_sprites = {}
    
    for img in images:
        sprite_sheet = pygame.image.load(join(path, img)).convert_alpha()
        sprites = []
        
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0, 0), rect)
            sprites.append(pygame.transform.scale2x(surface))
        
        if direction:
            all_sprites[img.replace(".png", "") + "_right"] = sprites
            all_sprites[img.replace(".png", "") + "_left"] = flip(sprites)
            
        else:
            all_sprites[img.replace(".png", "")] = sprites
            
    return all_sprites


def get_block(size):
    path = join("assets", "Terrain", "Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(96, 0, size, size)
    
    surface.blit(image, (0, 0), rect)
    
    return pygame.transform.scale2x(surface)


class Player(pygame.sprite.Sprite):
    COLOR = (255, 0, 0)
    GRAVITY = 1
    SPRITES = load_sprite_sheets("MainCharacters", "PinkMan", 32, 32, True)
    ANIMATION_DELAY = 3
    
    def __init__(self, x, y, width, height):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        
        
    def jump(self):
        self.y_vel = -self.GRAVITY * 8
        self.animation_count = 0
        self.jump_count += 1
        
        if self.jump_count == 1:
            self.fall_count = 0


    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy
        
        
    def move_left(self, vel):
        self.x_vel = -vel
        
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0
    
    
    def move_right(self, vel):
        self.x_vel = vel
        
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0
            
            
    def loop(self, fps):
        self.y_vel += min(1, (self.fall_count / fps) * self.GRAVITY)
        self.move(self.x_vel, self.y_vel)
        
        if self.hit:
            self.hit_count += 1
        
        if self.hit_count > fps * 2:
            self.hit = False
            
        self.fall_count += 1
        
        self.update_sprite()
        
        
    def landed(self):
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0
    
    
    def hit_head(self):
        self.count = 0
        self.y_vel = -1
    
    
    def is_hit(self):
        self.hit = True
        self.hit_count = 0
    
    
    def update_sprite(self):
        sprite_sheet = "idle"
        
        if self.hit:
            sprite_sheet = "hit"
            
        elif self.y_vel < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
                
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        
        elif self.y_vel > self.GRAVITY * 2:
            sprite_sheet = "fall"
            
        elif self.x_vel != 0:
            sprite_sheet = "run"

        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY % len(sprites))
        self.sprite = sprites[sprite_index]
        self.animation_count += 1
        
        self.update()


    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)
        
        
    def draw(self, window, offset_x):
        window.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))
        
        
class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name
    
    
    def draw(self, window, offset_x):
        window.blit(self.image, (self.rect.x - offset_x, self.rect.y))


class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size)
        block = get_block(size)
        self.image.blit(block, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)
        

class Fire(Object):
    ANIMATION_DELAY = 3
    
    def __init__(self,x, y, width, height):
        super().__init__(x, y, width, height, "fire")
        self.fire = load_sprite_sheets("Traps", "Fire", width, height)
        self.image = self.fire["off"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "off"
        
    
    def on(self):
        self.animation_name = "on"
    
    
    def off(self):
        self.animation_name = "off"
    
    
    def loop(self):
        sprites = self.fire[self.animation_name]
        sprite_index = (self.animation_count //
                        self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        
        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)
        
        if self.animation_count // self.ANIMATION_DELAY >= len(sprites):
            self.animation_count = 0     
    

def draw(window, bg_image, player, objects, offset_x):
    window.blit(bg_image, (0, 0))
    
    for object in objects:
        object.draw(window, offset_x)
    
    player.draw(window, offset_x)
    
    pygame.display.update()


def handle_vertical_collisions(player, objects, dy):
    collided_objects = []
    for object in objects:
        if pygame.sprite.collide_mask(player, object):
            collided_objects.append(object)
            if dy > 0:
                player.rect.bottom = object.rect.top
                player.landed()
            elif dy < 0:
                player.rect.top = object.rect.bottom
                player.hit_head()
        
            collided_objects.append(object)
    
    return collided_objects


def collide(player, objects, dx):
    player.move(dx, 0)
    player.update()
    collided_objects = None
    
    for object in objects:
        if pygame.sprite.collide_mask(player, object):
            collided_objects = object
            break
    
    player.move(-dx, 0)
    player.update()
    
    return collided_objects
            
    
def handle_movement(player, objects):
    keys = pygame.key.get_pressed()
    
    player.x_vel = 0
    collide_left = collide(player, objects, -PLAYER_VEL * 2)
    collide_right = collide(player, objects, PLAYER_VEL * 2)
    
    if keys[pygame.K_LEFT] and not collide_left:
        player.move_left(PLAYER_VEL)
        
    if keys[pygame.K_RIGHT] and not collide_right:
        player.move_right(PLAYER_VEL)
    
    vertical_collide =handle_vertical_collisions(player, objects, player.y_vel)
    to_check = [collide_left, collide_right, *vertical_collide]
    for object in to_check:
        if object and object.name == "fire":
            player.is_hit()
            
            
def start_menu(window):
    title_font = pygame.font.SysFont(None, 128)
    inst_font = pygame.font.SysFont(None, 64)
    
    running = True
    clock = pygame.time.Clock()
    
    bg_image = pygame.transform.scale(pygame.image.load(join("assets", "Background", "Mountains.png")), (WIDTH, HEIGHT))
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    running = False
                    
        window.blit(bg_image, (0, 0))
        
        title_surf = title_font.render("Platformer King", True, (0, 0, 255))
        inst_surf = inst_font.render("Press SPACE to start", True, (0, 0, 255))
        
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 250))
        inst_rect = inst_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        
        window.blit(title_surf, title_rect)
        window.blit(inst_surf, inst_rect)

        pygame.display.update()
        
        
def pause_menu(window):
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont(None, 96)
    instr_font = pygame.font.SysFont(None, 36)

    showing = True
    
    while showing:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT or event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                quit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    showing = False

        title_surf = title_font.render("Game Paused", True, (255, 255, 255))
        start_instr_surf = instr_font.render("Press SPACE to resume", True, (255, 255, 255))
        quit_instr_surf = instr_font.render("Press ESC to quit", True, (255, 255, 255))

        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        start_instr_rect = start_instr_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40))
        quit_instr_rect = quit_instr_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 80))

        padding = 24
        box_left = min(title_rect.left, start_instr_rect.left) - padding
        box_top = title_rect.top - padding
        box_right = max(title_rect.right, start_instr_rect.right) + padding
        box_bottom = quit_instr_rect.bottom + padding
        box_w = box_right - box_left
        box_h = box_bottom - box_top

        overlay = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        window.blit(overlay, (box_left, box_top))

        window.blit(title_surf, title_rect)
        window.blit(start_instr_surf, start_instr_rect)
        window.blit(quit_instr_surf, quit_instr_rect)

        pygame.display.update()
        
        
def game_over_menu(window):
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont(None, 96)
    instr_font = pygame.font.SysFont(None, 36)

    showing = True
    
    while showing:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                
                if event.key == pygame.K_ESCAPE:
                    return False
        
        title_surf = title_font.render("Game Over", True, (255, 255, 255))
        instr_surf = instr_font.render("Press R to restart or ESC to quit", True, (255, 255, 255))

        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        instr_rect = instr_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))

        padding = 24
        box_left = min(title_rect.left, instr_rect.left) - padding
        box_top = title_rect.top - padding
        box_right = max(title_rect.right, instr_rect.right) + padding
        box_bottom = instr_rect.bottom + padding
        box_w = box_right - box_left
        box_h = box_bottom - box_top

        overlay = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        window.blit(overlay, (box_left, box_top))

        window.blit(title_surf, title_rect)
        window.blit(instr_surf, instr_rect)

        pygame.display.update()
    

def main(window):
    clock = pygame.time.Clock()
    bg_image = pygame.transform.scale(pygame.image.load(join("assets", "Background", "Mountains.png")), (WIDTH, HEIGHT))
    
    start_menu(window)
    
    block_size = 96
    
    player = Player(100, 100, 50, 50)
    
    floor = [Block(i * block_size, HEIGHT - block_size, block_size)
             for i in range(-WIDTH * 2 // block_size, WIDTH * 2 // block_size)]
    terrain_group_1 = [Block(block_size * 3, HEIGHT - block_size * 4, block_size), Block(block_size * 4, HEIGHT - block_size * 4, block_size),
                       Block(block_size * 5, HEIGHT - block_size * 4, block_size), Block(block_size * 5, HEIGHT - block_size * 3, block_size)]
    terrain_group_2 = [Block(0, HEIGHT - block_size * 2, block_size), Block(block_size * -1, HEIGHT - block_size * 2, block_size),
                       Block(block_size * -1, HEIGHT - block_size * 3, block_size)]
    fire = Fire(225, HEIGHT - block_size - 64, 16, 32)
    
    fire.on()
    
    objects = [*floor, *terrain_group_1, fire, *terrain_group_2]
    
    offset_x = 0
    scroll_area_width = 200
    
    run = True
    while run:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                
                if event.key == pygame.K_ESCAPE:
                    pause_menu(window)
                    
        player.loop(FPS)
        fire.loop()
        
        handle_movement(player, objects)
        
        draw(window, bg_image, player, objects, offset_x)

        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or (
            (player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel
            
        if player.rect.y > HEIGHT:
            game_over = game_over_menu(window)
            
            if game_over:
                Player(100, 100, 50, 50)
            
            else:
                showing = False
                break
        
    pygame.quit()
    quit()
    

if __name__ == "__main__":
    main(window)
