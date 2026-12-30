# Render with ./rblood --export sales.svg sales.svg examples/sales.R
sales <- matrix(c( 8,  3,  7,  2,  5,  9,
                   9,  4,  6,  1,  4,  8,
                   3,  8,  4,  7,  5,  2,
                   1,  9,  2,  8,  6,  3),
                nrow = 6, dimnames = list(LETTERS[1:6], c("Q1", "Q2", "Q3", "Q4")))

# Keep quarters in calendar order. All six trends share the same scale.
ink <- "#113450"
teal <- "#087E82"
shades <- colorRampPalette(c("#EFF8F6", "#96DACE", "#07747E", ink), space = "Lab")(9)
quarter <- seq(115, 325, by = 70)
trend <- seq(385, 475, length.out = 4)

svg("sales.svg", width = 510/72, height = 5, pointsize = 16, bg = "white")
par(mar = rep(0, 4), xaxs = "i", yaxs = "i")
plot(c(0, 510), c(0, 360), type = "n", axes = FALSE, ann = FALSE)
text(c(42, quarter, 430), rep(328, 6), c("Region", colnames(sales), "Trend"), col = ink)

for (i in seq_len(nrow(sales))) {
    values <- sales[i, ]
    y <- 337 - i * 48
    text(42, y, rownames(sales)[i], col = ink)
    for (j in seq_along(quarter)) {
        x <- quarter[j]
        value <- values[j]
        rect(x - 33, y - 22, x + 33, y + 22, col = shades[value], border = NA)
        text(x, y, value, col = if (value >= 6) "white" else ink)
    }
    height <- y + (values - 5) * 3.8
    polygon(c(trend[1], trend, trend[4]), c(y - 19, height, y - 19),
            col = "#E5F5F1", border = NA)
    lines(trend, height, col = teal, lwd = 2.5)
    points(trend, height, col = teal, pch = 19, cex = 1.1)
}
dev.off()
