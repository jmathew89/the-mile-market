# Quantitative finance connection

The Mile Market uses race results to study how an estimate changes when new information becomes available. The model estimates an athlete's typical performance relative to the people they are competing against, then uses Bayesian shrinkage so that one result does not have too much influence.

## Fair-value estimation

The model's estimate is a statistical estimate of an athlete's typical relative performance. This is similar to fair-value analysis, where someone combines available information to estimate the value of an asset. The running estimate is not a traded price.

## Information arrival and price discovery

Bayesian updating gives a mathematical example of how an estimate changes when new evidence arrives. This is related to price discovery in financial markets, where prices and estimates adjust as new information becomes available.

## Bid-ask spreads and liquidity

A bid-ask spread is the difference between the price a buyer is willing to pay and the price a seller is willing to accept. Liquidity describes how easily someone can trade without moving the price too much. My race dataset has no financial quotes, order books, trades, or trading volumes, so it cannot be used to measure real spreads or liquidity.

## Inventory risk and adverse selection

Inventory risk is the risk that the value of an asset held by a market maker will change. Adverse selection is the risk of trading with someone who has better information. Both can affect the compensation ae liquidity provider requires. The project's numerical spread examples are hypothetical and do not come from race results.

## What my project does and does not test

The finance section explains the mathematical connection between estimation, uncertainty, and new information. The code analyzes athletic performance data. It does not model real financial markets or place trades.
