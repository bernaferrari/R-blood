# Compare two classifiers on the same 30 held-out iris flowers.
# Selecting every fifth row keeps ten flowers from each species.
test <- seq(5, nrow(iris), by = 5)
train <- iris[-test, ]
flowers <- iris[test, ]

tree <- rpart::rpart(Species ~ ., data = train,
                     control = rpart::rpart.control(xval = 0))
softmax <- nnet::multinom(Species ~ ., data = train, trace = FALSE)
tree.class <- predict(tree, flowers, type = "class")
softmax.class <- predict(softmax, flowers, type = "class")
print(c(tree = sum(tree.class == flowers$Species),
        multinomial = sum(softmax.class == flowers$Species)))

# Use an explicit cubic regression spline for a comparable fit in GNU R.
library(mgcv)
fit <- gam(mpg ~ s(wt, bs = "cr", k = 6), data = mtcars)
cars <- data.frame(wt = c(2, 3, 4))
print(round(predict(fit, newdata = cars), 3))
