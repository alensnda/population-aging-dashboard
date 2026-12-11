package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 分省老龄化排行行（按 60+ 占比排序）
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class RankDTO {

    /** 行政区划代码 */
    private Long adcode;

    /** 地区名 */
    private String regionName;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    private BigDecimal pct65Plus;

    /** 老年抚养比（%） */
    private BigDecimal depOld;

    /** 60 岁及以上人口（人） */
    private Long pop60Plus;
}