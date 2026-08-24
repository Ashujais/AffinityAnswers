#!/bin/bash

URL="https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv"

curl -s "$URL" |
awk -F',' '
NR == 1 {
    for (i = 1; i <= NF; i++) {
        if ($i == "Security") name = i
        if ($i == "Headquarters Location") location = i
        if ($i == "Founded") founded = i
    }
    next
}
{
    # Remove surrounding quotes
    gsub(/^"|"$/, "", $name)
    gsub(/^"|"$/, "", $location)
    gsub(/^"|"$/, "", $founded)

    # Extract the first 4-digit year
    match($founded, /[0-9]{4}/, year)

    if (year[0] != "")
        print year[0] "|" $name "|" $location
}' |
sort -n -t'|' -k1,1 |
awk -F'|' 'BEGIN {
    printf "%-8s %-45s %s\n", "Year", "Company", "Location"
    printf "%-8s %-45s %s\n", "----", "-------", "--------"
}
{
    printf "%-8s %-45s %s\n", $1, $2, $3
}'
