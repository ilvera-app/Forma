def billable(minutes, ceiling):
    return max(min(ceiling, minutes), 0)
