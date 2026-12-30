# Render with ./rblood --export galaxy.png galaxy.png examples/galaxy.R
set.seed(42)
png("galaxy.png", width = 1600, height = 880, bg = "#0B0717")
par(mar = rep(0, 4), xaxs = "i", yaxs = "i")
plot(c(-1, 1), c(-0.55, 0.55), type = "n", axes = FALSE, ann = FALSE)

# Tilt the disk toward the viewer, then rotate it in the picture plane.
disk <- function(x, y, size, colour) {
    y <- 0.46 * y
    points(0.84*x - 0.23*y, 0.23*x + 0.84*y, pch = 16, cex = size, col = colour)
}

# Scatter points along two logarithmic arms.
arms <- function(n, spread, offset, size, colour) {
    r <- sqrt(runif(n)) * runif(n, 0.5, 1.18)
    angle <- 5 * log(r + 0.09) + 0.12*sin(13*r) - 0.61 +
             rep(c(0, pi), n/2) + offset + rnorm(n, 0, spread)
    r <- r + rnorm(n, 0, 0.014)
    disk(r*cos(angle), r*sin(angle), size, colour)
}

points(runif(2800, -1, 1), runif(2800, -0.55, 0.55),
       pch = 16, cex = runif(2800, 0.08, 0.3), col = "#FFEBD948")

# Layer translucent gas, a dark dust lane and individual stars.
arms(20000, 0.62, 0, 4, "#892B7C0D")
arms(20000, 0.35, 0, 2.1, "#FF402916")
arms(12000, 0.13, 0.08, 1.3, "#FF854624")
arms(9000, 0.12, -0.24, 1.4, "#120A243A")
arms(24000, 0.46, 0, 0.14, "#FFA87978")
arms(6000, 0.18, 0.04, 0.24, "#FFF0CACA")

# A dense, warm bulge at the centre.
for (i in 1:3) {
    width <- c(0.19, 0.088, 0.034)[i]
    colour <- c("#FF55280C", "#FFA34C16", "#FFF4BD38")[i]
    disk(rnorm(4000, 0, width), rnorm(4000, 0, width), 3/i, colour)
}

# A few foreground stars with halos and diffraction spikes.
x <- runif(25, -0.97, 0.97)
y <- runif(25, -0.53, 0.53)
s <- runif(25, 0.25, 1.22)
for (i in 1:12) {
    points(x, y, pch = 16, cex = 6*s*(13-i)/12, col = "#FF96630A")
}
segments(x - 0.015*s, y, x + 0.015*s, y, col = "#FFDBBC80")
segments(x, y - 0.023*s, x, y + 0.023*s, col = "#FFDBBC80")
points(x, y, cex = s, pch = 16, col = "#FFFADB")
dev.off()
