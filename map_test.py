import os
import math
import random
import pygame
import threading

os.system("cls")
distances = []
colours = {
	"background": (0,0,0),
	"white": (184,184,184),
	"light blue": (52,143,235),
	"dark blue": (34, 98, 163),
	"green": (0,100,0),
	"brown": (50,40,0),
	"yellow": (194,178,128)
}

background = colours["background"]
brown = colours["brown"]
dark_blue = colours["dark blue"]
green = colours["green"]
light_blue = colours["light blue"]
white = colours["white"]
yellow = colours["yellow"]

config_shown = 0
screen_width = 1280
screen_height = 700
map_width = screen_width*5
map_height = screen_height*5
camera_x = 0
camera_y = 0
camera_zoom = 1.0
min_zoom = 0.50
camera_mode_speed = 10
window_title = "Bridge Command"
running = True
map_generating = False
last_scaled = None

day_time = 0.0
day_duration = 60000
delta_time = 0

pygame.init()
screen = pygame.display.set_mode((screen_width,screen_height))
map_surface = pygame.Surface((map_width,map_height))
clock = pygame.time.Clock()
pygame.display.set_caption(window_title)

def generate_random_map():
	global map_generating
	map_generating = True
	distances.clear()
	for i in range(map_width//10):
			for j in range(map_height//10):
				random_noise = random.randint(-1, 1)
				left_edge_width_distance = i
				left_edge_height_distance = j
				right_edge_width_distance = map_width//10 - 1 - i
				right_edge_height_distance = (map_height//10 - 1) - j
				min_distance = min(left_edge_width_distance,left_edge_height_distance,right_edge_width_distance,right_edge_height_distance)
				if min_distance <= 24:
					min_distance += random_noise
				distances.append(min_distance)
				if min_distance > 24:
					colour = green
				elif min_distance > 22:
					colour = brown
				elif min_distance > 20:
					colour = yellow
				elif min_distance > 5:
					colour = light_blue
				else:
					colour = dark_blue
				pygame.draw.rect(map_surface, colour, (i*10, j*10, 10, 10))
	map_generating = False

def draw_text_with_offset_from_corner(x_offset,y_offset,text,size,colour):
	font = pygame.font.Font(None,size)
	surface = font.render(text,True,colour)
	screen.blit(surface,(x_offset,y_offset))

thread = threading.Thread(target=generate_random_map)
thread.start()

while running:
	keys = pygame.key.get_pressed()
	delta_time = clock.tick(1200)
	fps = 1000/delta_time
	if keys[pygame.K_t]:
		delta_time *= 10
	day_time += delta_time
	day_time = day_time % day_duration
	sun_factor = day_time/day_duration
	point_in_day = math.sin(sun_factor*math.pi)
	colour_alpha = int((1 - point_in_day) * 180)
	tint_overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
	tint_overlay.fill((0, 0, 40, colour_alpha))

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_SPACE and map_generating == False:
				thread = threading.Thread(target=generate_random_map)
				thread.start()
			if event.key == pygame.K_r:
				camera_x = 0
				camera_y = 0
			if event.key == pygame.K_EQUALS:
				camera_zoom += 0.25
			if event.key == pygame.K_MINUS:
				camera_zoom -= 0.25
			if event.key == pygame.K_q:
				config_shown = 1-config_shown
	if keys[pygame.K_UP]:
		camera_y -= camera_mode_speed/camera_zoom
	if keys[pygame.K_DOWN]:
		camera_y += camera_mode_speed/camera_zoom
	if keys[pygame.K_LEFT]:
		camera_x -= camera_mode_speed/camera_zoom
	if keys[pygame.K_RIGHT]:
		camera_x += camera_mode_speed/camera_zoom
	
	camera_zoom = max(min_zoom, min(camera_zoom, 3.0))

	visible_map_width = int(screen_width / camera_zoom)
	visible_map_height = int(screen_height / camera_zoom)

	camera_x = max(0, min(camera_x, map_width - visible_map_width))
	camera_y = max(0, min(camera_y, map_height - visible_map_height))
	camera_x = int(camera_x)
	camera_y = int(camera_y)

	if not map_generating:
		cropped = map_surface.subsurface((camera_x, camera_y, visible_map_width, visible_map_height))
		scaled = pygame.transform.scale(cropped, (screen_width, screen_height))
		last_scaled = scaled

	screen.fill(background)
	
	if last_scaled is not None:
		screen.blit(last_scaled, (0, 0))
	screen.blit(tint_overlay, (0, 0))

	draw_text_with_offset_from_corner(0,0, f"X: {camera_x} Y: {camera_y} Zoom: {camera_zoom:.2f}", 50, white)
	if config_shown:
		draw_text_with_offset_from_corner(0,50,f"Day Time: {day_time} FPS: {round(fps,2)} Speed Up: {keys[pygame.K_t]}",50,white)

	pygame.display.flip()