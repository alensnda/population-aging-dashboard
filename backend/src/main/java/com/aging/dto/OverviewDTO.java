package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 大屏顶部 KPI 概览
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class OverviewDTO {

    /** 数据年份 */
    private Integer year;

    /** 60 岁及以上人口（人） */
    private Long pop60Plus;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    private BigDecimal pct65Plus;

    /** 老年人口抚养比（%） */
    private BigDecimal depOld;

    /** 每千名老人机构床位数（张，派生） */
    private BigDecimal bedsPer1000;
}