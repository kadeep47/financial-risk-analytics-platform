#include "cashflow_calculator.h"
#include <algorithm>
#include <cmath>
#include <future>
#include <thread>

// Very simplified date math for MVP: assuming 30 days every month, or simplified periodic addition.
// In a real system we'd use <chrono> with Howard Hinnant's date library.

std::vector<Cashflow> CashflowCalculator::calculate_loan_cashflows(const Instrument& inst) {
    std::vector<Cashflow> flows;

    // Standard EMI formula: E = P * r * (1+r)^n / ((1+r)^n - 1)
    int periods_per_year = (inst.payment_frequency == PaymentFrequency::MONTHLY) ? 12 : 4;
    double r = inst.interest_rate / periods_per_year;
    // Approximating tenure to 5 years if not provided strictly by date diff in MVP
    int n = 5 * periods_per_year;

    double emi = 0.0;
    if (r == 0.0) {
        emi = inst.notional / n;
    } else {
        double factor = std::pow(1.0 + r, n);
        emi = inst.notional * r * factor / (factor - 1.0);
    }

    flows.reserve(static_cast<size_t>(n));
    double remaining_principal = inst.notional;
    for (int i = 1; i <= n; ++i) {
        double interest = remaining_principal * r;
        double principal = emi - interest;

        // Final period adjustment
        if (i == n) {
            principal = remaining_principal;
            emi = principal + interest;
        }

        remaining_principal -= principal;

        flows.push_back({
            inst.instrument_id,
            "period_" + std::to_string(i),
            principal,
            interest,
            emi
        });
    }

    return flows;
}

std::vector<Cashflow> CashflowCalculator::calculate_bond_cashflows(const Instrument& inst) {
    std::vector<Cashflow> flows;
    int periods_per_year = (inst.payment_frequency == PaymentFrequency::MONTHLY) ? 12 : 4;
    double current_coupon = inst.notional * (inst.interest_rate / periods_per_year);
    int n = 5 * periods_per_year; // Approx 5 yrs

    flows.reserve(static_cast<size_t>(n));
    for (int i = 1; i <= n; ++i) {
        double principal = (i == n) ? inst.notional : 0.0;
        flows.push_back({
            inst.instrument_id,
            "period_" + std::to_string(i),
            principal,
            current_coupon,
            principal + current_coupon
        });
    }

    return flows;
}

std::vector<Cashflow> CashflowCalculator::calculate_deposit_cashflows(const Instrument& inst) {
    std::vector<Cashflow> flows;
    // Simple maturity deposit
    int periods_per_year = (inst.payment_frequency == PaymentFrequency::MONTHLY) ? 12 : 4;
    int n = 1 * periods_per_year; // Approx 1 yr

    double interest = inst.notional * inst.interest_rate; // simple interest
    flows.reserve(1);
    flows.push_back({
        inst.instrument_id,
        "period_" + std::to_string(n),
        inst.notional,
        interest,
        inst.notional + interest
    });

    return flows;
}

std::vector<Cashflow> CashflowCalculator::calculate_all(const std::vector<Instrument>& instruments) {
    std::vector<Cashflow> all_flows;
    if (instruments.empty()) {
        return all_flows;
    }

    // hardware_concurrency() may return 0 if the hint is not available.
    const size_t num_threads = std::max<size_t>(1, std::thread::hardware_concurrency());
    std::vector<std::future<std::vector<Cashflow>>> futures;

    auto process_range = [&instruments](size_t start, size_t end) {
        std::vector<Cashflow> local_flows;
        local_flows.reserve(end - start);
        for (size_t idx = start; idx < end; ++idx) {
            const auto& inst = instruments[idx];
            std::vector<Cashflow> flows;
            if (inst.instrument_type == InstrumentType::LOAN) {
                flows = calculate_loan_cashflows(inst);
            } else if (inst.instrument_type == InstrumentType::BOND) {
                flows = calculate_bond_cashflows(inst);
            } else {
                flows = calculate_deposit_cashflows(inst);
            }
            local_flows.insert(local_flows.end(), flows.begin(), flows.end());
        }
        return local_flows;
    };

    size_t batch_size = (instruments.size() + num_threads - 1) / num_threads;
    for (size_t i = 0; i < instruments.size(); i += batch_size) {
        size_t end = std::min(i + batch_size, instruments.size());
        futures.push_back(std::async(std::launch::async, process_range, i, end));
    }

    size_t total_flows = 0;
    std::vector<std::vector<Cashflow>> results;
    results.reserve(futures.size());
    for (auto& f : futures) {
        auto res = f.get();
        total_flows += res.size();
        results.push_back(std::move(res));
    }

    all_flows.reserve(total_flows);
    for (auto& res : results) {
        all_flows.insert(all_flows.end(), res.begin(), res.end());
    }

    return all_flows;
}
