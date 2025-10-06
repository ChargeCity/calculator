import React, { createContext, useContext, useState } from 'react';

// Mock exchange rates (in production, this would come from a real API)
const EXCHANGE_RATES = {
  USD: 1.0,
  EUR: 0.85,
  GBP: 0.73,
  CAD: 1.35,
  AUD: 1.45,
  JPY: 110.0,
  CHF: 0.92,
  SEK: 10.5,
  NOK: 10.8,
  DKK: 6.3
};

const CURRENCY_SYMBOLS = {
  USD: '$',
  EUR: '€',
  GBP: '£',
  CAD: 'C$',
  AUD: 'A$',
  JPY: '¥',
  CHF: 'CHF',
  SEK: 'kr',
  NOK: 'kr',
  DKK: 'kr'
};

const CURRENCY_NAMES = {
  USD: 'US Dollar',
  EUR: 'Euro',
  GBP: 'British Pound',
  CAD: 'Canadian Dollar',
  AUD: 'Australian Dollar',
  JPY: 'Japanese Yen',
  CHF: 'Swiss Franc',
  SEK: 'Swedish Krona',
  NOK: 'Norwegian Krone',
  DKK: 'Danish Krone'
};

const CurrencyContext = createContext();

export const useCurrency = () => {
  const context = useContext(CurrencyContext);
  if (!context) {
    throw new Error('useCurrency must be used within a CurrencyProvider');
  }
  return context;
};

export const CurrencyProvider = ({ children }) => {
  const [currency, setCurrency] = useState('USD');

  const convertAmount = (amount, fromCurrency = 'USD', toCurrency = currency) => {
    if (fromCurrency === toCurrency) return amount;
    
    // Convert to USD first, then to target currency
    const usdAmount = amount / EXCHANGE_RATES[fromCurrency];
    return usdAmount * EXCHANGE_RATES[toCurrency];
  };

  const formatCurrency = (amount, currencyCode = currency, showCode = false) => {
    const symbol = CURRENCY_SYMBOLS[currencyCode];
    const convertedAmount = convertAmount(amount, 'USD', currencyCode);
    
    let formattedNumber;
    if (currencyCode === 'JPY') {
      formattedNumber = Math.round(convertedAmount).toLocaleString();
    } else {
      formattedNumber = convertedAmount.toLocaleString(undefined, {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
      });
    }
    
    if (showCode) {
      return `${symbol}${formattedNumber} ${currencyCode}`;
    }
    
    return `${symbol}${formattedNumber}`;
  };

  const formatCurrencyInput = (amount, currencyCode = currency) => {
    return convertAmount(amount, 'USD', currencyCode);
  };

  const convertInputToUSD = (amount, fromCurrency = currency) => {
    return convertAmount(amount, fromCurrency, 'USD');
  };

  const getCurrencySymbol = (currencyCode = currency) => {
    return CURRENCY_SYMBOLS[currencyCode];
  };

  const getCurrencyName = (currencyCode = currency) => {
    return CURRENCY_NAMES[currencyCode];
  };

  const getAvailableCurrencies = () => {
    return Object.keys(CURRENCY_SYMBOLS).map(code => ({
      code,
      name: CURRENCY_NAMES[code],
      symbol: CURRENCY_SYMBOLS[code]
    }));
  };

  return (
    <CurrencyContext.Provider
      value={{
        currency,
        setCurrency,
        convertAmount,
        formatCurrency,
        formatCurrencyInput,
        convertInputToUSD,
        getCurrencySymbol,
        getCurrencyName,
        getAvailableCurrencies,
        exchangeRates: EXCHANGE_RATES
      }}
    >
      {children}
    </CurrencyContext.Provider>
  );
};