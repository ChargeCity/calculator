import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Separator } from './ui/separator';
import { Button } from './ui/button';
import { 
  TrendingUp, 
  DollarSign, 
  Calendar, 
  PieChart, 
  BarChart3,
  Download,
  AlertCircle
} from 'lucide-react';
import { useCurrency } from '../contexts/CurrencyContext';

const ROIResults = ({ results }) => {
  const { formatCurrency } = useCurrency();
  if (!results) {
    return (
      <Card className="border-2 border-dashed border-slate-200">
        <CardContent className="flex flex-col items-center justify-center py-16">
          <BarChart3 className="h-16 w-16 text-slate-300 mb-4" />
          <h3 className="text-lg font-semibold text-slate-600 mb-2">No Results Yet</h3>
          <p className="text-slate-500 text-center max-w-md">
            Fill in the cost and revenue information in the previous tabs to see your ROI analysis.
          </p>
        </CardContent>
      </Card>
    );
  }

  const getROIStatus = (roi) => {
    if (roi >= 20) return { status: 'excellent', color: 'bg-emerald-500', text: 'Excellent' };
    if (roi >= 15) return { status: 'good', color: 'bg-green-500', text: 'Good' };
    if (roi >= 10) return { status: 'fair', color: 'bg-yellow-500', text: 'Fair' };
    return { status: 'poor', color: 'bg-red-500', text: 'Poor' };
  };

  const roiStatus = getROIStatus(results.roi);

  return (
    <div className="space-y-6">
      {/* Key Metrics Overview */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="border-2 border-emerald-200 bg-emerald-50/50">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-emerald-600 text-sm font-medium">ROI</p>
                <p className="text-3xl font-bold text-emerald-700">{results.roi}%</p>
                <Badge variant="secondary" className={`mt-2 ${roiStatus.color} text-white`}>
                  {roiStatus.text}
                </Badge>
              </div>
              <TrendingUp className="h-8 w-8 text-emerald-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-2 border-blue-200 bg-blue-50/50">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-600 text-sm font-medium">Payback Period</p>
                <p className="text-3xl font-bold text-blue-700">{results.paybackPeriod}</p>
                <p className="text-blue-600 text-sm">years</p>
              </div>
              <Calendar className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-2 border-purple-200 bg-purple-50/50">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-600 text-sm font-medium">Total Investment</p>
                <p className="text-2xl font-bold text-purple-700">
                  ${results.totalInvestment.toLocaleString()}
                </p>
              </div>
              <DollarSign className="h-8 w-8 text-purple-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-2 border-amber-200 bg-amber-50/50">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-amber-600 text-sm font-medium">5-Year Profit</p>
                <p className="text-2xl font-bold text-amber-700">
                  ${results.fiveYearProfit.toLocaleString()}
                </p>
              </div>
              <PieChart className="h-8 w-8 text-amber-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Profitability Analysis */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5 text-slate-600" />
            Annual Financial Summary
          </CardTitle>
          <CardDescription>
            First year revenue, costs, and profit breakdown
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid md:grid-cols-3 gap-6">
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-slate-600">Annual Revenue</span>
                <span className="font-semibold text-emerald-600">
                  ${results.annualRevenue.toLocaleString()}
                </span>
              </div>
              <Progress value={100} className="h-2" />
            </div>

            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-slate-600">Annual Costs</span>
                <span className="font-semibold text-red-600">
                  ${results.annualCosts.toLocaleString()}
                </span>
              </div>
              <Progress 
                value={(results.annualCosts / results.annualRevenue) * 100} 
                className="h-2" 
              />
            </div>

            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-slate-600">Annual Profit</span>
                <span className="font-semibold text-emerald-600">
                  ${results.annualProfit.toLocaleString()}
                </span>
              </div>
              <Progress 
                value={(results.annualProfit / results.annualRevenue) * 100} 
                className="h-2" 
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Cost Breakdown */}
      <Card>
        <CardHeader>
          <CardTitle>Investment Breakdown</CardTitle>
          <CardDescription>
            Where your initial investment will be allocated
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex justify-between items-center py-3">
              <span className="font-medium">Equipment Costs</span>
              <span className="font-semibold">
                ${results.costBreakdown.equipment.toLocaleString()}
              </span>
            </div>
            <Separator />
            
            <div className="flex justify-between items-center py-3">
              <span className="font-medium">Installation Costs</span>
              <span className="font-semibold">
                ${results.costBreakdown.installation.toLocaleString()}
              </span>
            </div>
            <Separator />
            
            <div className="flex justify-between items-center py-3 bg-slate-50 px-4 rounded">
              <span className="font-semibold">Total Initial Investment</span>
              <span className="font-bold text-lg">
                ${results.totalInvestment.toLocaleString()}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Yearly Projections */}
      <Card>
        <CardHeader>
          <CardTitle>5-Year Profit Projections</CardTitle>
          <CardDescription>
            Expected yearly profits with growth assumptions
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {results.yearlyProfits.map((year, index) => (
              <div key={year.year} className="grid grid-cols-4 gap-4 py-3 border-b border-slate-100 last:border-b-0">
                <div className="font-medium">Year {year.year}</div>
                <div className="text-emerald-600">
                  ${year.revenue.toLocaleString()}
                </div>
                <div className="text-red-600">
                  ${year.costs.toLocaleString()}
                </div>
                <div className="font-semibold text-slate-900">
                  ${year.profit.toLocaleString()}
                </div>
              </div>
            ))}
            
            <div className="grid grid-cols-4 gap-4 py-3 bg-slate-50 rounded font-semibold">
              <div>Total</div>
              <div className="text-emerald-600">
                ${results.yearlyProfits.reduce((sum, year) => sum + year.revenue, 0).toLocaleString()}
              </div>
              <div className="text-red-600">
                ${results.yearlyProfits.reduce((sum, year) => sum + year.costs, 0).toLocaleString()}
              </div>
              <div className="text-slate-900">
                ${results.fiveYearProfit.toLocaleString()}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Key Insights & Recommendations */}
      <Card className="border-2 border-blue-200">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertCircle className="h-5 w-5 text-blue-600" />
            Key Insights & Recommendations
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-3">
            {results.roi >= 15 ? (
              <div className="flex items-start gap-3 p-4 bg-emerald-50 rounded-lg">
                <div className="w-2 h-2 bg-emerald-500 rounded-full mt-2"></div>
                <div>
                  <p className="font-medium text-emerald-800">Strong ROI Potential</p>
                  <p className="text-emerald-700 text-sm">
                    Your projected ROI of {results.roi}% indicates excellent investment potential.
                  </p>
                </div>
              </div>
            ) : results.roi >= 10 ? (
              <div className="flex items-start gap-3 p-4 bg-yellow-50 rounded-lg">
                <div className="w-2 h-2 bg-yellow-500 rounded-full mt-2"></div>
                <div>
                  <p className="font-medium text-yellow-800">Moderate ROI</p>
                  <p className="text-yellow-700 text-sm">
                    Consider optimizing costs or increasing pricing to improve ROI.
                  </p>
                </div>
              </div>
            ) : (
              <div className="flex items-start gap-3 p-4 bg-red-50 rounded-lg">
                <div className="w-2 h-2 bg-red-500 rounded-full mt-2"></div>
                <div>
                  <p className="font-medium text-red-800">Low ROI Warning</p>
                  <p className="text-red-700 text-sm">
                    Current projections show low returns. Review costs and usage assumptions.
                  </p>
                </div>
              </div>
            )}

            {results.paybackPeriod <= 3 ? (
              <div className="flex items-start gap-3 p-4 bg-blue-50 rounded-lg">
                <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                <div>
                  <p className="font-medium text-blue-800">Quick Payback</p>
                  <p className="text-blue-700 text-sm">
                    Your {results.paybackPeriod}-year payback period is excellent for this industry.
                  </p>
                </div>
              </div>
            ) : null}
          </div>
        </CardContent>
      </Card>

      {/* Export Options */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col sm:flex-row gap-4">
            <Button className="flex-1" variant="outline">
              <Download className="h-4 w-4 mr-2" />
              Export PDF Report
            </Button>
            <Button className="flex-1" variant="outline">
              <Download className="h-4 w-4 mr-2" />
              Export Excel Data
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default ROIResults;