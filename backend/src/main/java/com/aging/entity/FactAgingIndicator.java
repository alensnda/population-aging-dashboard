package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;

/**
 * 老龄化指标（2010/2020 分省 + 全国年度序列 2008—2025）
 */
@Data
@TableName("fact_aging_indicator")
public class FactAgingIndicator {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 行政区划代码；0=全国 */
    private Long regionAdcode;

    /** 地区名 */
    private String regionName;

    /** 数据年份 */
    private Integer year;

    /** 总人口（人） */
    private Long totalPop;

    /** 0-14 岁人口（人） */
    @TableField("pop_0_14")
    private Long pop0To14;

    /** 15-59 岁人口（人，2010 口径） */
    @TableField("pop_15_59")
    private Long pop15To59;

    /** 60 岁及以上人口（人） */
    @TableField("pop_60_plus")
    private Long pop60Plus;

    /** 65 岁及以上人口（人） */
    @TableField("pop_65_plus")
    private Long pop65Plus;

    /** 0-14 岁占比（%） */
    @TableField("pct_0_14")
    private BigDecimal pct0To14;

    /** 15-59 岁占比（%） */
    @TableField("pct_15_59")
    private BigDecimal pct15To59;

    /** 60 岁及以上占比（%）—— 老龄化率 */
    @TableField("pct_60_plus")
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    @TableField("pct_65_plus")
    private BigDecimal pct65Plus;

    /** 总抚养比（%） */
    private BigDecimal depTotal;

    /** 少儿抚养比（%） */
    private BigDecimal depChild;

    /** 老年抚养比（%） */
    private BigDecimal depOld;

    /** 来源标识 */
    private String dataSource;
}