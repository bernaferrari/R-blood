# Render with ./rblood --export volcano.png volcano.png examples/volcano.R
# An oblique view of Mount Eden with exaggerated relief.
z <- volcano - min(volcano)
x <- 0.86 * row(z) - 0.69 * col(z)
y <- 0.54 * z - 0.34 * row(z) - 0.47 * col(z)

# Visit the terrain from the far corner to the near corner. Each column of
# tiles holds four corners and an NA separator for polygon().
n <- nrow(z)
index <- matrix(seq_along(z), nrow = n)
i <- as.vector(index[-n, -ncol(z)])
corners <- rbind(i, i + 1, i + 1 + n, i + n)
tiles <- rbind(corners, NA)

# Light the slopes facing the upper left, keeping the summit warm.
height <- colMeans(matrix(z[corners], nrow = 4))
slope <- z[i + n] - z[i + 1]
light <- round(pmax(0, pmin(100, height + 2 * slope))) + 1
fill <- colorRampPalette(c("#250D26", "#6E103C", "#C11B41", "#FC513A", "#FFBE66"))(101)
edge <- colorRampPalette(c("#8C1A49", "#F53C47", "#FF8458", "#FFF0BA"))(101)

png("volcano.png", width = 1360, height = 960, bg = "#190A19")
par(mar = rep(0, 4), xaxs = "i", yaxs = "i")
plot(range(x) + c(-6, 6), range(y) + c(-6, 6),
     type = "n", axes = FALSE, ann = FALSE)
polygon(x[tiles], y[tiles], col = fill[light], border = edge[light], lwd = 1.6)
dev.off()
