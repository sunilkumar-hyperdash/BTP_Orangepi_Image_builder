from functools import reduce
from typing import List


def mean(some_numbers: List[float]) -> float:
    if len(some_numbers) == 0:
        return 0
    total = reduce(lambda accumulator, point: accumulator + point, some_numbers, 0.0)
    return total / len(some_numbers)


def intersection(a_list, another_list):
    result = [value for value in a_list if value in another_list]
    return result


def slope_intercept(points: List[List[float]]) -> (float, float):
    n = len(points)
    if n < 2:
        raise ValueError("At least two points are required to calculate a slope")
    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]
    ave_x = mean(x_values)
    ave_y = mean(y_values)

    numerator = sum([point[0] * (point[1] - ave_y) for point in points])
    denominator = sum([point[0] * (point[0] - ave_x) for point in points])
    if denominator == 0:
        raise ValueError("The slope is undefined when the denominator is zero")
    slope = numerator / denominator
    intercept = ave_y - slope * ave_x

    return slope, intercept
