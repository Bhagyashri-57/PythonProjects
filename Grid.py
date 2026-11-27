
import numpy as np
import matplotlib.pyplot as plt

# Step 1: Set grid size
SIZE = 6

# Step 2: Generate random gradient vectors
np.random.seed(10)

angles = np.random.rand(SIZE + 1, SIZE + 1) * 2 * np.pi

gradients = np.dstack((np.cos(angles), np.sin(angles)))

# Step 3: Fade function for smooth interpolation
def fade(t):
    return 6 * t**5 - 15 * t**4 + 10 * t**3

# Step 4: Linear interpolation
def lerp(a, b, t):
    return a + t * (b - a)

# Step 5: Calculate dot product
def dot_grid_gradient(ix, iy, x, y):
    dx = x - ix
    dy = y - iy

    gradient = gradients[ix, iy]

    return dx * gradient[0] + dy * gradient[1]

# Step 6: Generate Perlin Noise
def perlin(x, y):

    x0 = int(x)
    y0 = int(y)

    x1 = x0 + 1
    y1 = y0 + 1

    sx = fade(x - x0)
    sy = fade(y - y0)

    n0 = dot_grid_gradient(x0, y0, x, y)
    n1 = dot_grid_gradient(x1, y0, x, y)

    ix0 = lerp(n0, n1, sx)

    n0 = dot_grid_gradient(x0, y1, x, y)
    n1 = dot_grid_gradient(x1, y1, x, y)

    ix1 = lerp(n0, n1, sx)

    value = lerp(ix0, ix1, sy)

    return value

# Step 7: Create a 6 x 6 grid
grid = np.zeros((SIZE, SIZE))

for i in range(SIZE):
    for j in range(SIZE):
        grid[i, j] = perlin(i * 0.5, j * 0.5)

# Step 8: Print grid values
print("Perlin Noise 6 x 6 Grid")
print("---------------------------")

for row in grid:
    for value in row:
        print(f"{value:7.3f}", end=" ")
    print()

# Step 9: Display the grid
plt.figure(figsize=(7, 6))

plt.imshow(grid, cmap="terrain", interpolation="nearest")

for i in range(SIZE):
    for j in range(SIZE):
        plt.text(j, i, f"{grid[i,j]:.2f}",
                ha="center", va="center",
                color="black")

plt.title("Perlin Noise - 6 x 6 Grid")
plt.xlabel("X Axis")
plt.ylabel("Y Axis")
plt.colorbar(label="Noise Values")
plt.xticks(range(SIZE))
plt.yticks(range(SIZE))

plt.show()
